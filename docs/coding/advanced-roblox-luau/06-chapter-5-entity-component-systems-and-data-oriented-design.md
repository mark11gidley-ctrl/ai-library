# Chapter 5: Entity component systems and data-oriented design


A rift in Rift Raiders can hold 300 drones, 2,000 projectiles, 150 loot crates and a few hundred pickups, all changing every frame. Written as one object per thing, with a class hierarchy (`Enemy`, then `FlyingEnemy`, then `ShieldedFlyingEnemy`), the code becomes rigid: a "shielded crate" needs a new class, and every per-frame update walks thousands of scattered tables. An **entity component system** (ECS) organises the same game differently: things are just ids, their data lives in per-component arrays, and behaviour lives in systems that process every entity with a given set of components.

This chapter builds a small ECS from scratch so you understand exactly what libraries such as jecs and Matter do, measures it honestly against plain objects, and then uses it for Rift Raiders' drones. One finding is worth stating up front: **a naive ECS can be slower than plain objects.** The benefits come from the data layout and from how flexible the design is, and you only get the speed if your hot loops are written to use the layout.

## 5.1 Entities, components and systems

- An **entity** is an id, a number, and nothing else. It has no methods and no data of its own.
- A **component** is one kind of data an entity can have: `Position`, `Velocity`, `Health`, `Target`, `Shielded`. A component with no data (just presence) is a **tag**.
- A **system** is a function that runs every frame (or on some schedule) over every entity that has a particular set of components. `MovementSystem` processes everything with `Position` and `Velocity`; `ShieldSystem` processes everything with `Health` and `Shielded`.

A shielded crate is then not a new class. It is an entity with `Position`, `Health`, `Loot` and `Shielded`, and every system that cares about any of those handles it automatically. Adding a "burning" status to anything, drones, crates or players, is one component and one system.

## 5.2 Why layout matters

A modern CPU is far faster at arithmetic than at fetching memory, so it reads memory in chunks and guesses what you will read next. Walking an array in order is the best case: every fetch brings in the next values too. Following a pointer to a different table for each object is the worst case: each object can be anywhere.

Luau tables are not C structs, and a Luau array of `vector` values is still an array of references in most cases, so the effect in Luau is smaller than in C++ engines. It is still real, and there is a second, Luau-specific win: a loop that touches two parallel arrays does fewer table lookups than a loop that calls a method on each object, because each method call looks up the method through `__index`, sets up a call frame and looks up two fields by name.

The measurements in Section 5.6 put numbers on both effects.

## 5.3 Sparse sets

The ECS in this chapter stores each component in a **sparse set**: three arrays that together give constant-time add, remove, lookup and in-order iteration.

- `dense` holds the entities that have the component, packed with no gaps.
- `values` holds each entity's data, at the same position as the entity in `dense`.
- `sparse` maps an entity's index to its position (its **slot**) in `dense`.

To check whether entity 42 has `Health`, look up `sparse[42]` to get a slot, then confirm `dense[slot] == 42`. To remove it, move the last entry into its slot and shorten the arrays by one (a **swap-remove**), so the arrays never have holes. Iterating `dense` and `values` in order visits every entity with the component, in tightly packed arrays.

```text
Health storage after adding entities 7, 3 and 12, then removing 7:

  add 7, 3, 12        remove 7 (12 moves into slot 1)
  dense  = [7, 3, 12]  dense  = [12, 3]
  values = [80, 100, 40]  values = [40, 100]
  sparse = {7=1, 3=2, 12=3}  sparse = {3=2, 12=1}
```

## 5.4 Entity ids and generations

Entity ids get reused. If a drone (id 42) is destroyed and a loot crate later gets id 42, any system still holding "42" as its target would now be targeting a crate. The fix is a **generation**: each entity slot has a counter that goes up when the entity is destroyed, and the id combines slot and generation. The World in this chapter uses `id = index + generation * 2^20`, giving about a million live entities. The old drone was `42 + 0 * 2^20`; the crate is `42 + 1 * 2^20`; the stale id no longer matches, and `world:alive(oldId)` returns `false`.

## 5.5 The World

Here is the whole ECS:

```luau
--!strict
-- World: a small entity component system built on sparse sets.
-- Entities are numbers. Components are ids made by world:component().
-- Each component stores its data in dense arrays, so a system that touches
-- one component walks memory in order, with no per-entity tables.
-- Runs in any Luau.

local INDEX_BITS = 0x100000 -- 2^20 entity slots; the rest of the number is the generation

export type Entity = number
export type Component = number
export type Storage = {
	name: string,
	dense: { Entity },
	values: { any },
	sparse: { [number]: number },
}

local World = {}
World.__index = World

type WorldFields = {
	_storages: { Storage },
	_generations: { number }, -- per entity index
	_free: { number }, -- recycled entity indexes
	_live: { boolean }, -- per entity index
	_nextIndex: number,
	_alive: number,
}
export type World = setmetatable<WorldFields, typeof(World)>

function World.new(): World
	return setmetatable({
		_storages = {},
		_generations = {},
		_free = {},
		_live = {},
		_nextIndex = 1,
		_alive = 0,
	}, World)
end

local function indexOf(e: Entity): number
	return e % INDEX_BITS
end

function World.component(self: World, name: string): Component
	table.insert(self._storages, { name = name, dense = {}, values = {}, sparse = {} })
	return #self._storages
end

function World.entity(self: World): Entity
	local index = table.remove(self._free)
	if index == nil then
		index = self._nextIndex
		self._nextIndex += 1
		self._generations[index] = 0
	end
	self._live[index] = true
	self._alive += 1
	return index + self._generations[index] * INDEX_BITS
end

-- An entity id is alive only if its generation matches; old ids to a
-- recycled slot are dead, so stale references cannot touch the new entity.
function World.alive(self: World, e: Entity): boolean
	local index = indexOf(e)
	local gen = self._generations[index]
	return self._live[index] == true and e == index + gen * INDEX_BITS
end

function World.set(self: World, e: Entity, c: Component, value: any)
	assert(value ~= nil, "use remove to clear a component")
	local s = self._storages[c]
	local index = indexOf(e)
	local slot = s.sparse[index]
	if slot and s.dense[slot] == e then
		s.values[slot] = value
		return
	end
	local n = #s.dense + 1
	s.dense[n] = e
	s.values[n] = value
	s.sparse[index] = n
end

function World.get(self: World, e: Entity, c: Component): any
	local s = self._storages[c]
	local slot = s.sparse[indexOf(e)]
	if slot and s.dense[slot] == e then
		return s.values[slot]
	end
	return nil
end

function World.has(self: World, e: Entity, c: Component): boolean
	return self:get(e, c) ~= nil
end

-- Swap-remove: the last entry moves into the removed slot, so arrays stay dense.
function World.remove(self: World, e: Entity, c: Component)
	local s = self._storages[c]
	local index = indexOf(e)
	local slot = s.sparse[index]
	if not slot or s.dense[slot] ~= e then
		return
	end
	local last = #s.dense
	local lastEntity = s.dense[last]
	s.dense[slot] = lastEntity
	s.values[slot] = s.values[last]
	s.sparse[indexOf(lastEntity)] = slot
	s.dense[last] = nil
	s.values[last] = nil
	s.sparse[index] = nil
end

function World.despawn(self: World, e: Entity)
	if not self:alive(e) then
		return
	end
	for c in self._storages do
		self:remove(e, c)
	end
	local index = indexOf(e)
	self._generations[index] += 1
	self._live[index] = false
	table.insert(self._free, index)
	self._alive -= 1
end

function World.count(self: World): number
	return self._alive
end

function World.size(self: World, c: Component): number
	return #self._storages[c].dense
end

-- Direct access to a component's arrays, for hot systems. Read dense and
-- values; write values[slot] in place. Never add or remove entries through it.
function World.view(self: World, c: Component): Storage
	return self._storages[c]
end

-- query(A, B, ...) returns an iterator over entities that have every listed
-- component, yielding the entity and each value. It walks the smallest
-- storage backwards, so removing the CURRENT entity's components, or
-- despawning it, during iteration is safe.
-- :without(C) excludes entities that have C.
export type Query = {
	without: (self: Query, ...Component) -> Query,
	iter: (self: Query) -> () -> (Entity, ...any),
}

function World.query(self: World, ...: Component): Query
	local wanted = { ... }
	local excluded: { Component } = {}
	local world = self
	local q = {}

	function q:without(...: Component): Query
		for _, c in { ... } do
			table.insert(excluded, c)
		end
		return q :: any
	end

	function q:iter()
		local storages = table.create(#wanted)
		local smallest = 1
		for i, c in wanted do
			storages[i] = world._storages[c]
			if #storages[i].dense < #storages[smallest].dense then
				smallest = i
			end
		end
		local driver = storages[smallest]
		local i = #driver.dense + 1
		local count = #wanted
		local values = table.create(count)
		return function(): any
			while true do
				i -= 1
				if i < 1 then
					return nil
				end
				local e = driver.dense[i]
				if e == nil then
					continue -- the driver shrank under us (an entity was despawned)
				end
				local index = e % INDEX_BITS
				local matched = true
				for k = 1, count do
					local s = storages[k]
					local slot = s.sparse[index]
					if not slot or s.dense[slot] ~= e then
						matched = false
						break
					end
					values[k] = s.values[slot]
				end
				if matched then
					for _, c in excluded do
						local s = world._storages[c]
						local slot = s.sparse[index]
						if slot and s.dense[slot] == e then
							matched = false
							break
						end
					end
				end
				if matched then
					-- Returning values directly for small counts avoids table.unpack.
					if count == 1 then
						return e, values[1]
					elseif count == 2 then
						return e, values[1], values[2]
					elseif count == 3 then
						return e, values[1], values[2], values[3]
					end
					return e, table.unpack(values, 1, count)
				end
			end
		end
	end

	return q :: any
end

return World
```

How each part works:

1. `component(name)` creates an empty sparse set and returns its number. Component ids are small integers, so storages live in an array.
2. `entity()` reuses a freed slot if there is one, otherwise takes the next index. It marks the slot live and returns the combined id.
3. `set`, `get`, `has` and `remove` are the sparse-set operations from Section 5.3. Each confirms `dense[slot] == e`, comparing the full id including the generation, so a stale id never matches.
4. `despawn` removes every component, bumps the generation and frees the slot.
5. `query(A, B)` finds the storage with the fewest entries (the **driver**) and walks it backwards. For each entity it checks the other storages through their sparse maps. Walking the smallest set means a query for `Health + Shielded` visits the 5 shielded entities, not the 3,000 with health.
6. Walking **backwards** makes it safe for a system to remove the current entity's components or despawn it during iteration: the swap-remove only moves entries from the end, which the walk has already passed.
7. `view(c)` exposes a component's arrays directly, for the hottest systems (Section 5.6).

The tests include a property test: random sequences of creates, sets, removes and despawns are applied to both the World and a plain table of tables, and every query must agree. It passes 300 random sequences.

```luau
local Spec = require("./Spec")
local World = require("./World")
local Property = require("./Property")
local Rng = require("./Rng")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

describe("World basics", function()
	it("sets, gets, checks and removes components", function()
		local w = World.new()
		local Health = w:component("Health")
		local e = w:entity()
		w:set(e, Health, 100)
		expect(w:get(e, Health)).toBe(100)
		expect(w:has(e, Health)).toBe(true)
		w:remove(e, Health)
		expect(w:get(e, Health)).toBeNil()
	end)
	it("recycles ids with a new generation so stale ids are dead", function()
		local w = World.new()
		local Tag = w:component("Tag")
		local a = w:entity()
		w:set(a, Tag, true)
		w:despawn(a)
		local b = w:entity()
		expect(b ~= a).toBe(true)
		expect(b % 0x100000).toBe(a % 0x100000)
		expect(w:alive(a)).toBe(false)
		expect(w:alive(b)).toBe(true)
		w:set(b, Tag, "new")
		expect(w:get(a, Tag)).toBeNil()
	end)
	it("queries entities with all components, excluding some", function()
		local w = World.new()
		local Pos, Vel, Dead = w:component("Pos"), w:component("Vel"), w:component("Dead")
		local moving, still, corpse = w:entity(), w:entity(), w:entity()
		w:set(moving, Pos, 1) w:set(moving, Vel, 2)
		w:set(still, Pos, 5)
		w:set(corpse, Pos, 9) w:set(corpse, Vel, 1) w:set(corpse, Dead, true)
		local seen = {}
		for e, p, v in w:query(Pos, Vel):without(Dead):iter() do
			table.insert(seen, { e, p, v })
		end
		expect(seen).toEqual({ { moving, 1, 2 } })
	end)
	it("allows despawning the current entity during iteration", function()
		local w = World.new()
		local Life = w:component("Life")
		for i = 1, 10 do
			local e = w:entity()
			w:set(e, Life, i)
		end
		for e, life in w:query(Life):iter() do
			if life % 2 == 0 then w:despawn(e) end
		end
		local left = {}
		for _, life in w:query(Life):iter() do table.insert(left, life) end
		table.sort(left)
		expect(left).toEqual({ 1, 3, 5, 7, 9 })
		expect(w:count()).toBe(5)
	end)
end)

describe("World matches a naive model (property)", function()
	-- Random operations are applied to the World and to a plain table of
	-- tables. After every sequence, queries must agree.
	local ops = Property.Gen.array(Property.Gen.int(1, 1000), 60)
	it("agrees with the model over 300 random sequences", function()
		local report = Property.check(ops, function(seq)
			local w = World.new()
			local A, B = w:component("A"), w:component("B")
			local model = {} -- entity -> { A = v?, B = v? }
			local live = {}
			local rng = Rng.new(#seq)
			for _, op in seq do
				local kind = op % 5
				if kind == 0 or #live == 0 then
					local e = w:entity()
					model[e] = {}
					table.insert(live, e)
				else
					local pos = rng:int(1, #live)
					local e = live[pos]
					if kind == 1 then w:set(e, A, op) model[e].A = op
					elseif kind == 2 then w:set(e, B, op) model[e].B = op
					elseif kind == 3 then w:remove(e, A) model[e].A = nil
					else
						w:despawn(e) model[e] = nil
						table.remove(live, pos)
					end
				end
			end
			local fromWorld, fromModel = {}, {}
			for e, a, b in w:query(A, B):iter() do fromWorld[e] = a .. ":" .. b end
			for e, c in model do
				if c.A and c.B then fromModel[e] = c.A .. ":" .. c.B end
			end
			return Spec.deepEqual(fromWorld, fromModel)
		end, 300, 11)
		expect(report.ok).toBe(true)
	end)
end)
Spec.run()
```

## 5.6 Measuring honestly

The benchmark moves 10,000 drones for 600 frames (ten seconds of gameplay at 60 frames per second), four ways:

```luau
-- Benchmark: moving 10,000 drones for 600 frames, three ways.
local World = require("./World")
local N, FRAMES, DT = 10000, 600, 1 / 60

-- 1. One table per drone, with a method (object style).
local Drone = {}
Drone.__index = Drone
function Drone.new(i) return setmetatable({ pos = vector.create(i, 0, 0), vel = vector.create(1, 0, 0.5) }, Drone) end
function Drone:update(dt) self.pos += self.vel * dt end
local drones = {}
for i = 1, N do drones[i] = Drone.new(i) end
local t0 = os.clock()
for _ = 1, FRAMES do for i = 1, N do drones[i]:update(DT) end end
local oop = os.clock() - t0

-- 2. The World from this chapter.
local w = World.new()
local Pos, Vel = w:component("Pos"), w:component("Vel")
for i = 1, N do local e = w:entity() w:set(e, Pos, vector.create(i, 0, 0)) w:set(e, Vel, vector.create(1, 0, 0.5)) end
t0 = os.clock()
for _ = 1, FRAMES do
	for e, p, v in w:query(Pos, Vel):iter() do w:set(e, Pos, p + v * DT) end
end
local ecsGeneric = os.clock() - t0

-- 3. Structure of arrays: the layout an ECS gives you, walked directly.
local px, vx = table.create(N), table.create(N)
for i = 1, N do px[i] = vector.create(i, 0, 0) vx[i] = vector.create(1, 0, 0.5) end
t0 = os.clock()
for _ = 1, FRAMES do for i = 1, N do px[i] += vx[i] * DT end end
local soa = os.clock() - t0

print(string.format("objects %.3f s | ECS query %.3f s | arrays %.3f s", oop, ecsGeneric, soa))

-- 4. The World, with a hot system written against view(): walk Vel's dense
-- arrays and find each entity's Pos slot through the sparse map.
local INDEX = 0x100000
t0 = os.clock()
for _ = 1, FRAMES do
	local pos, vel = w:view(Pos), w:view(Vel)
	local pDense, pValues, pSparse = pos.dense, pos.values, pos.sparse
	local vDense, vValues = vel.dense, vel.values
	for i = 1, #vDense do
		local e = vDense[i]
		local slot = pSparse[e % INDEX]
		if slot and pDense[slot] == e then
			pValues[slot] += vValues[i] * DT
		end
	end
end
local ecsView = os.clock() - t0
print(string.format("ECS view %.3f s", ecsView))
```

Results on the open-source Luau VM (interpreted, no native code generation, with Luau's safe environment on as in Roblox), best of three runs, converted to time per frame:

| Approach | Total for 600 frames | Per frame |
| --- | --- | --- |
| One object per drone, with an `update` method | 0.241 s | 0.40 ms |
| ECS generic `query` with `world:set` | 1.20 s | 2.00 ms |
| ECS `view`, writing slots in place | 0.194 s | 0.32 ms |
| Plain parallel arrays, no ECS at all | 0.081 s | 0.14 ms |

A second benchmark splits the generic query's cost: iterating alone takes 0.74 s for the 600 frames (1.2 ms per frame), and the `world:set` calls add the rest.

What the numbers say:

- **The convenient generic query is five times slower than objects.** Each entity costs a closure call, a sparse lookup per component, a generation check and several returned values. `world:set` then repeats the lookups to write the result.
- **Written against the layout, the same ECS beats objects by about a fifth.** The `view` loop walks the `Velocity` arrays in order and writes `Position` values in place, with no calls per entity.
- **Plain arrays are three times faster still.** That is the ceiling: when every entity has every component, a sparse set's lookups are pure overhead.

So use the generic query for the many systems that touch dozens of entities, where clarity matters more than microseconds, and write the handful of systems that touch thousands per frame (movement, projectiles, steering) against `view`. Then measure on a real device with the MicroProfiler (Chapter 11), because phones and native code change the ratios.

### Archetypes

Production ECS libraries avoid the per-entity sparse lookups by storing entities in **archetypes**: tables of entities that have exactly the same set of components, with one column per component. A query finds the archetypes that contain all its components and walks their columns directly, like the plain-array case above. Adding or removing a component moves the entity to another archetype, which is slower than a sparse-set add. Archetypes win when components change rarely and queries run often, which is most games.

jecs is a widely used archetype ECS for Luau, available on Wally. Matter is an older, popular sparse-set-style ECS with good debugging tools. The World in this chapter is smaller and easier to read than either; if your profile shows ECS iteration as a cost, switching to jecs is the next step. Its API uses the same ideas: `world:component()`, `world:entity()`, `world:set`, `world:get`, `world:query`, plus relationship pairs. Check its documentation for the current API, which changes between versions.

## 5.7 Systems and their order

A system is a function of the world and the frame's time step. Rift Raiders' drone systems:

```luau
--!strict
-- ReplicatedStorage/Shared/Rules/DroneSystems (Runs in any Luau)
local World = require("./World")

export type Components = {
	Position: World.Component,
	Velocity: World.Component,
	Target: World.Component, -- the entity id being chased
	Speed: World.Component,
	Health: World.Component,
	Lifetime: World.Component, -- seconds left
	Dead: World.Component, -- tag
}

local Systems = {}

-- Steer each drone towards its target at its speed.
function Systems.chase(world: World.World, c: Components, _dt: number)
	for e, pos, target, speed in world:query(c.Position, c.Target, c.Speed):without(c.Dead):iter() do
		local targetPos = if world:alive(target) then world:get(target, c.Position) else nil
		if targetPos then
			local offset = targetPos - pos
			local distance = vector.magnitude(offset)
			if distance > 0.5 then
				world:set(e, c.Velocity, offset / distance * speed)
			else
				world:set(e, c.Velocity, vector.zero)
			end
		else
			world:remove(e, c.Target) -- target gone: stop chasing
		end
	end
end

-- Hot loop: written against view() (Section 5.6).
function Systems.move(world: World.World, c: Components, dt: number)
	local pos, vel = world:view(c.Position), world:view(c.Velocity)
	local pDense, pValues, pSparse = pos.dense, pos.values, pos.sparse
	for i, e in vel.dense do
		local slot = pSparse[e % 0x100000]
		if slot and pDense[slot] == e then
			pValues[slot] += vel.values[i] * dt
		end
	end
end

function Systems.expire(world: World.World, c: Components, dt: number)
	for e, life in world:query(c.Lifetime):iter() do
		if life - dt <= 0 then
			world:set(e, c.Dead, true)
		else
			world:set(e, c.Lifetime, life - dt)
		end
	end
	for e, health in world:query(c.Health):without(c.Dead):iter() do
		if health <= 0 then
			world:set(e, c.Dead, true)
		end
	end
end

-- Runs last: everything marked Dead this frame is removed.
function Systems.cleanup(world: World.World, c: Components, _dt: number)
	for e in world:query(c.Dead):iter() do
		world:despawn(e)
	end
end

Systems.order = { Systems.chase, Systems.move, Systems.expire, Systems.cleanup }

return Systems
```

A test runs the systems for 100 frames on a small scene: one drone chases a player entity, one projectile expires, and a drone with no health is removed.

```luau
local Spec = require("./Spec")
local World = require("./World")
local Systems = require("./DroneSystems")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

describe("Drone systems", function()
	it("chase, move, expire and clean up over 100 frames", function()
		local w = World.new()
		local c = {
			Position = w:component("Position"), Velocity = w:component("Velocity"),
			Target = w:component("Target"), Speed = w:component("Speed"),
			Health = w:component("Health"), Lifetime = w:component("Lifetime"),
			Dead = w:component("Dead"),
		}
		local player = w:entity()
		w:set(player, c.Position, vector.create(10, 0, 0))
		local drone = w:entity()
		w:set(drone, c.Position, vector.zero)
		w:set(drone, c.Velocity, vector.zero)
		w:set(drone, c.Target, player)
		w:set(drone, c.Speed, 6)
		w:set(drone, c.Health, 50)
		local bullet = w:entity()
		w:set(bullet, c.Position, vector.zero)
		w:set(bullet, c.Velocity, vector.create(0, 0, 30))
		w:set(bullet, c.Lifetime, 0.5)
		local wreck = w:entity()
		w:set(wreck, c.Health, 0)
		for _ = 1, 100 do
			for _, system in Systems.order do system(w, c, 1 / 60) end
		end
		-- The drone reaches the player (within the 0.5 stud stop radius).
		local p = w:get(drone, c.Position)
		expect(vector.magnitude(p - vector.create(10, 0, 0))).toBeLessThan(0.6)
		-- The bullet lived 0.5 s and the wreck had no health: both are gone.
		expect(w:alive(bullet)).toBe(false)
		expect(w:alive(wreck)).toBe(false)
		expect(w:count()).toBe(2)
	end)
	it("stops chasing when the target is despawned", function()
		local w = World.new()
		local c = {
			Position = w:component("Position"), Velocity = w:component("Velocity"),
			Target = w:component("Target"), Speed = w:component("Speed"),
			Health = w:component("Health"), Lifetime = w:component("Lifetime"),
			Dead = w:component("Dead"),
		}
		local target = w:entity()
		w:set(target, c.Position, vector.create(5, 0, 0))
		local drone = w:entity()
		w:set(drone, c.Position, vector.zero)
		w:set(drone, c.Target, target)
		w:set(drone, c.Speed, 4)
		w:despawn(target)
		Systems.chase(w, c, 1 / 60)
		expect(w:has(drone, c.Target)).toBe(false)
	end)
end)
Spec.run()
```

The order is a list, decided in one place, not an accident of which script loaded first. Two conventions keep it sane:

- **Deaths are deferred.** Systems mark entities `Dead`; only `cleanup`, the last system, despawns them. Every system in a frame therefore sees the same set of entities, and nothing despawns an entity another system is about to read.
- **Reads before writes of the same component.** `chase` writes `Velocity`, then `move` reads it in the same frame. If the order were reversed, every drone would react one frame late. Write the order down and keep it in review.

## 5.8 Connecting the ECS to Roblox instances

The ECS holds the truth; Roblox instances are how players see it. A **render system** keeps the two in step:

1. When an entity gains a `Model` component with no instance yet, clone the drone model and remember it in a `Instance` component.
2. Each frame, write each entity's `Position` into its model's pivot.
3. When an entity is despawned, destroy or pool its model.

```luau
--!strict
-- ServerScriptService/Server/Services/Rift/DroneRenderSystem (Studio)
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local World = require(ReplicatedStorage.Shared.Util.World)

local templates = ReplicatedStorage.Assets.Drones
local folder = Instance.new("Folder")
folder.Name = "Drones"
folder.Parent = workspace

local instances: { [number]: Model } = {}

local function render(world: World.World, c: any)
	-- Create models for new drones.
	for e, kind in world:query(c.ModelKind):iter() do
		if instances[e] == nil then
			local model = (templates:FindFirstChild(kind) :: Model):Clone()
			model.Parent = folder
			instances[e] = model
		end
	end
	-- Move models, batched: one BulkMoveTo call for all drones.
	local parts: { BasePart } = {}
	local cframes: { CFrame } = {}
	for e, model in instances do
		local pos = world:get(e, c.Position)
		if pos == nil or not world:alive(e) then
			model:Destroy()
			instances[e] = nil
		elseif model.PrimaryPart then
			table.insert(parts, model.PrimaryPart)
			table.insert(cframes, CFrame.new(pos))
		end
	end
	workspace:BulkMoveTo(parts, cframes, Enum.BulkMoveMode.FireCFrameChanged)
end

return render
```

`workspace:BulkMoveTo` moves many parts in one engine call, which is much cheaper than setting `CFrame` on each part from Luau. The drone models here are anchored and unwelded except to their primary part, so moving the primary part is enough; the physics engine does not simulate them, the ECS does.

On the server, these models replicate to clients like any other instance, which is simple but costs bandwidth for every position change. Chapter 6 replaces this with an ECS-aware replication system that sends compact snapshots and lets clients render drones themselves.

## 5.9 When not to use an ECS

An ECS is a tool for many similar things changing every frame. It is the wrong tool for:

- **Unique, rich objects with complex lifecycles**: the round state machine, a player's trade session, the matchmaker. These are services or objects (Chapter 2), not entities.
- **Small counts.** Ten NPCs do not need an ECS; a list of objects is clearer.
- **Anything already modelled well by Roblox instances.** UI, sounds and physics-driven props are fine as instances.

Rift Raiders uses the ECS for drones, projectiles, pickups and status effects, and plain services for everything else. The two meet at clear points: a service spawns entities, and a system fires a typed signal when something notable happens (a drone died, carrying loot), which services listen to.

## 5.10 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Holding entity ids without checking `alive` | A recycled id makes systems act on the wrong entity | Generations, and `alive` checks on stored references |
| Despawning in the middle of the system order | Later systems in the frame see a half-removed entity | Mark `Dead`; despawn in a final cleanup system |
| Using the generic query for the hottest loop | Five times slower than plain objects | `view` and in-place writes for the few hot systems |
| A component per field (`PosX`, `PosY`, `PosZ`) | Three lookups instead of one | Group data that is always used together (`vector`) |
| Storing Roblox instances as the source of truth | Every read crosses into the engine; logic cannot run outside Studio | ECS data is truth; instances are a rendered view |
| Systems that depend on load order | Behaviour changes when a file is renamed | One explicit system order list |
| An ECS for a handful of objects | More code, no gain | Plain objects or a service |

## Exercises

1. **A status effect.** Add a `Burning` component holding `{ damagePerSecond: number, secondsLeft: number }` and a `burn` system that deals damage to `Health` each frame and removes `Burning` when it runs out. It must work on drones, crates and anything else with `Health`. Write tests for a drone that burns to death and a crate that survives.
2. **Query count.** Add `World.queryCount(self, ...)` returning how many entities match, without allocating a result table. Test it against counting with the iterator.
3. **Hot projectiles.** Rewrite `Systems.expire`'s lifetime loop against `view` so it decrements lifetimes in place, and marks expired entities `Dead`. Explain why it is safe to call `world:set(e, c.Dead, true)` while walking `Lifetime`'s arrays but not safe to call `world:remove(e, c.Lifetime)`.
4. **Generations overflow.** With `2^20` slots and generations stored in the rest of a Luau number, how many times can one slot be reused before ids stop being exact integers? Show the arithmetic, and say whether Rift Raiders needs to worry.
5. **Benchmark it yourself.** Extend the benchmark with a fifth approach: objects stored in an array, updated by a plain function `update(drone, dt)` instead of a method. Predict whether it is faster than the method version, run it, and explain the result.
