# Chapter 4: Object-oriented patterns in Luau


Luau has no `class` keyword, yet most Roblox games are full of objects: weapons, enemies, pets, shops, rounds. This chapter shows the three ways Roblox programmers build objects (metatable classes, closure objects and plain data with functions), how to do inheritance and why composition usually beats it, and the *component* pattern that ties objects to tagged instances in the world. Shard Rush gains two tested objects: a `Cooldown` class and a `StateMachine` for its round loop.

## 4.1 Why objects at all

An object bundles some state with the functions that work on it. In a game that is natural: an enemy has health and a target, and functions to take damage and choose a new target. Objects help when:

- **There are many of the same thing.** Thirty shards, twelve players' sessions, ten turrets.
- **State and behaviour belong together.** A cooldown's "ready at" time is meaningless without the function that checks it.
- **The thing has a life cycle.** It is created, lives, and must be cleaned up.

When none of these apply (a list of upgrade definitions, a function that formats numbers), plain modules of functions are simpler, and this book uses them. Do not make everything a class.

## 4.2 Metatable classes

The classic Luau class is a table of methods used as the metatable of each object. When code reads a field the object does not have, `__index` sends the lookup to the class table, where the methods live:

```lua
--!strict
-- Runs in any Luau
local Turret = {}
Turret.__index = Turret

type TurretData = {
	name: string,
	ammo: number,
	range: number,
}
export type Turret = setmetatable<TurretData, typeof(Turret)>

function Turret.new(name: string, range: number): Turret
	local self = { name = name, ammo = 10, range = range }
	return setmetatable(self, Turret)
end

function Turret.fire(self: Turret): boolean
	if self.ammo <= 0 then
		return false
	end
	self.ammo -= 1
	return true
end

function Turret.reload(self: Turret)
	self.ammo = 10
end

local north = Turret.new("North", 40)
north:fire()
north:fire()
print(north.name, north.ammo) --> North  8
```

Three details to get right:

- **`Turret.__index = Turret`.** Without it, method lookups on objects fail with "attempt to call a nil value".
- **The colon.** `north:fire()` is `north.fire(north)`. Defining methods with `function Turret.fire(self: Turret)` (dot plus an explicit typed `self`) works better with the type checker than `function Turret:fire()`, whose implicit `self` the old solver types loosely.
- **The type.** Under the new solver, `setmetatable<TurretData, typeof(Turret)>` describes "a `TurretData` table whose metatable is `Turret`". With the old solver, use `typeof(setmetatable({} :: TurretData, Turret))`; the `Cooldown` module below does that, because it works with both solvers.

Methods are shared: a thousand turrets have one copy of `fire`, which is why metatable classes are the memory-efficient choice when you create many objects.

## 4.3 Closure objects

The alternative builds each object from local variables and functions that capture them. This book's `RateLimiter` and `Signal` (Chapters 9 and 6) are closure objects:

```lua
--!strict
-- Runs in any Luau
export type Counter = {
	increment: (self: Counter) -> number,
	value: (self: Counter) -> number,
}

local function newCounter(step: number): Counter
	local count = 0 -- private: nothing outside can reach it
	local counter = {}
	function counter.increment(_self: Counter): number
		count += step
		return count
	end
	function counter.value(_self: Counter): number
		return count
	end
	return counter :: Counter
end

local c = newCounter(5)
c:increment()
print(c:value()) --> 5
```

| | Metatable class | Closure object |
| --- | --- | --- |
| Memory per object | Small: data only | Larger: a closure per method per object |
| Private state | By convention (a leading `_` on field names) | Truly private |
| Types | Need `setmetatable` type or `typeof` trick | Plain table type |
| Speed of method calls | Fast (Luau caches `__index` lookups) | Fast |
| Good for | Hundreds or thousands of objects | A few long-lived objects, services |

Either is idiomatic. Pick one style per project for similar kinds of thing, so readers know what to expect.

## 4.4 Inheritance

Metatables can chain: a subclass's methods table has the base class as its own `__index`, so lookups fall through from object to subclass to base:

```lua
--!strict
-- Runs in any Luau
local Enemy = {}
Enemy.__index = Enemy

function Enemy.new(name: string, health: number)
	return setmetatable({ name = name, health = health }, Enemy)
end

function Enemy.describe(self): string
	return `{self.name} ({self.health} hp)`
end

function Enemy.takeDamage(self, amount: number)
	self.health = math.max(0, self.health - amount)
end

local Boss = setmetatable({}, { __index = Enemy })
Boss.__index = Boss

function Boss.new(name: string, health: number, armour: number)
	local self = Enemy.new(name, health)
	self.armour = armour
	return setmetatable(self, Boss)
end

function Boss.takeDamage(self, amount: number) -- override
	Enemy.takeDamage(self, math.max(0, amount - self.armour)) -- call the base version
end

local boss = Boss.new("Crystal Golem", 500, 20)
boss:takeDamage(50)
print(boss:describe()) --> Crystal Golem (470 hp)
```

This listing leaves types off, because typed inheritance in Luau is awkward: each level needs its own data type, and the checker cannot easily express "a `Boss` is also an `Enemy`". That awkwardness is a hint. Deep hierarchies (`Entity` → `Character` → `Enemy` → `FlyingEnemy` → `Dragon`) become rigid: a flying friendly NPC does not fit anywhere. Keep inheritance to one level, if you use it at all.

## 4.5 Composition

*Composition* builds objects from smaller parts instead of a family tree. An enemy *has* a health component, a movement component and an attack component; a turret has health and an attack but no movement. Each part is small, testable and reusable:

```lua
--!strict
-- Runs in any Luau
type Health = { current: number, max: number }
type Attack = { damage: number, cooldown: number }

type Thing = { name: string, health: Health?, attack: Attack? }

local function damage(target: Thing, amount: number)
	local health = target.health
	if health then
		health.current = math.max(0, health.current - amount)
	end
end

local wall: Thing = { name = "Wall", health = { current = 300, max = 300 } }
local turret: Thing = { name = "Turret", health = { current = 100, max = 100 }, attack = { damage = 12, cooldown = 1 } }

damage(wall, 50)
damage(turret, 50)
print(wall.health and wall.health.current, turret.attack and turret.attack.damage) --> 250  12
```

Functions that work on "anything with health" handle walls, turrets and players alike. Large games push this all the way to an *entity component system*, where entities are just ids, components are plain data stored in tables by type, and *systems* are functions that run each frame over every entity with a given set of components. Community libraries such as `jecs` and `matter` do this for Roblox. For a game the size of Shard Rush, ordinary composition is plenty.

## 4.6 Components bound to tagged instances

Roblox adds a twist: many objects correspond to instances in the world. A turret object belongs to a turret model. The *component* pattern links them through `CollectionService` tags: when an instance with tag `Turret` appears, create a `Turret` object for it; when it disappears, clean the object up.

A small generic binder does the bookkeeping once:

```lua
--!strict
-- Studio · ReplicatedStorage/Shared/TagBinder
local CollectionService = game:GetService("CollectionService")

export type Lifecycle = { destroy: (self: any) -> () }

-- Calls `create(instance)` for every instance with `tag`, now and later,
-- and `object:destroy()` when the instance loses the tag or leaves the game.
local function bind<T>(tag: string, create: (Instance) -> (T & Lifecycle)?): () -> ()
	local objects: { [Instance]: T & Lifecycle } = {}

	local function added(instance: Instance)
		if objects[instance] then
			return
		end
		local ok, object = pcall(create, instance)
		if ok and object then
			objects[instance] = object
		elseif not ok then
			warn(`{tag} component failed on {instance:GetFullName()}: {object}`)
		end
	end

	local function removed(instance: Instance)
		local object = objects[instance]
		if object then
			objects[instance] = nil
			object:destroy()
		end
	end

	local addedConn = CollectionService:GetInstanceAddedSignal(tag):Connect(added)
	local removedConn = CollectionService:GetInstanceRemovedSignal(tag):Connect(removed)
	for _, instance in CollectionService:GetTagged(tag) do
		task.spawn(added, instance)
	end

	-- Returned function unbinds everything.
	return function()
		addedConn:Disconnect()
		removedConn:Disconnect()
		for instance in objects do
			removed(instance)
		end
	end
end

return { bind = bind }
```

A component is then a class with a constructor that receives its instance and a `destroy` method:

```lua
--!strict
-- Studio · ServerScriptService/Services/JumpPadComponent
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TagBinder = require(ReplicatedStorage.Shared.TagBinder)

local JumpPad = {}
JumpPad.__index = JumpPad

function JumpPad.new(instance: Instance)
	if not instance:IsA("BasePart") then
		return nil
	end
	local self = setmetatable({ part = instance, uses = 0 }, JumpPad)
	self.connection = instance.Touched:Connect(function()
		self.uses += 1
	end)
	return self
end

function JumpPad.destroy(self)
	self.connection:Disconnect()
end

local JumpPadComponent = {}
function JumpPadComponent.start()
	TagBinder.bind("JumpPad", JumpPad.new)
end
return JumpPadComponent
```

Designers tag parts in Studio; programmers write one class. The pattern survives streaming (Chapter 18) because tag signals fire as instances stream in and out, so components on the client come and go with the parts they control.

## 4.7 Shard Rush: a Cooldown class

Several features need "this player may do X again in N seconds": the dash, the drinking fountain, title changes. The `Cooldown` class captures it once. It is a metatable class, typed so that it works under both type solvers, and tested in Chapter 19's suite:

```lua
--!strict
-- Cooldown: a small class (metatable style) that tracks when each key may act again.
-- The clock is injected so tests control time; on Roblox pass os.clock.

local Cooldown = {}
Cooldown.__index = Cooldown

type CooldownData = {
	duration: number,
	clock: () -> number,
	readyAt: { [any]: number },
}

export type Cooldown = typeof(setmetatable({} :: CooldownData, Cooldown))

function Cooldown.new(duration: number, clock: () -> number): Cooldown
	assert(duration >= 0, "duration must not be negative")
	local self: CooldownData = { duration = duration, clock = clock, readyAt = {} }
	return setmetatable(self, Cooldown)
end

-- True if `key` may act now. Does not start the cooldown.
function Cooldown.isReady(self: Cooldown, key: any): boolean
	return self.clock() >= (self.readyAt[key] or -math.huge)
end

-- Seconds until `key` may act again (0 if ready).
function Cooldown.remaining(self: Cooldown, key: any): number
	return math.max(0, (self.readyAt[key] or -math.huge) - self.clock())
end

-- If ready, start the cooldown and return true; otherwise return false.
function Cooldown.try(self: Cooldown, key: any): boolean
	if not self:isReady(key) then
		return false
	end
	self.readyAt[key] = self.clock() + self.duration
	return true
end

function Cooldown.forget(self: Cooldown, key: any)
	self.readyAt[key] = nil
end

return Cooldown
```

The dash service from Chapter 11 becomes:

```lua
--!strict
-- Studio · DashService with Cooldown
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Cooldown = require(ReplicatedStorage.Shared.Cooldown)

local dashCooldown = Cooldown.new(2, os.clock)

local function onDashRequest(player: Player): boolean
	return dashCooldown:try(player)
end
```

`try` checks and starts the cooldown in one step, with no yield in between, so two requests arriving together cannot both pass. Call `dashCooldown:forget(player)` in `PlayerRemoving`.

## 4.8 Shard Rush: a round state machine

Chapter 21's round loop moves through phases: waiting for players, intermission, playing, ended. Written as a loop with flags, it is easy to end up in an impossible state (two rounds at once after an error, "ended" without "playing"). A *finite state machine* lists the states and the allowed moves between them, and refuses anything else:

```lua
--!strict
-- StateMachine: a finite state machine with explicit allowed transitions.
-- Shard Rush's round loop uses one, so an illegal jump (say, ended -> playing)
-- is an error caught in testing instead of a confusing bug in a live server.

export type StateMachine = {
	current: (self: StateMachine) -> string,
	can: (self: StateMachine, to: string) -> boolean,
	go: (self: StateMachine, to: string) -> (),
	onEnter: (self: StateMachine, state: string, handler: (from: string) -> ()) -> (),
}

local StateMachine = {}

-- `transitions` maps each state to the list of states it may move to.
function StateMachine.new(initial: string, transitions: { [string]: { string } }): StateMachine
	assert(transitions[initial] ~= nil, `unknown initial state {initial}`)
	local state = initial
	local enterHandlers: { [string]: { (string) -> () } } = {}
	local machine = {}

	function machine.current(_self: StateMachine): string
		return state
	end

	function machine.can(_self: StateMachine, to: string): boolean
		local allowed = transitions[state]
		return allowed ~= nil and table.find(allowed, to) ~= nil
	end

	function machine.go(self: StateMachine, to: string)
		if not self:can(to) then
			error(`illegal transition {state} -> {to}`, 2)
		end
		local from = state
		state = to
		for _, handler in enterHandlers[to] or {} do
			handler(from)
		end
	end

	function machine.onEnter(_self: StateMachine, target: string, handler: (string) -> ())
		assert(transitions[target] ~= nil, `unknown state {target}`)
		local list = enterHandlers[target] or {}
		enterHandlers[target] = list
		table.insert(list, handler)
	end

	return machine :: StateMachine
end

return StateMachine
```

The round's states and transitions:

```lua
--!strict
-- Runs in any Luau
local StateMachine = require("StateMachine")

local round = StateMachine.new("waiting", {
	waiting = { "intermission" },
	intermission = { "playing", "waiting" }, -- back to waiting if players leave
	playing = { "ended" },
	ended = { "intermission", "waiting" },
})

round:onEnter("playing", function(from)
	print(`round started (was {from})`)
end)

round:go("intermission")
round:go("playing")
print(round:current()) --> playing
print(round:can("waiting")) --> false: a running round must end first
```

The machine is pure, so its rules are tested without a server: an illegal jump is an error in the test suite, not a mystery in a live game. Chapter 21 drives it from `RoundService`.

## 4.9 Common mistakes

- **Forgetting `__index`.** Objects created with `setmetatable(self, Class)` where `Class.__index` is unset cannot find their methods.
- **Calling a method with a dot.** `turret.fire()` passes no `self`; the method then errors on `self.ammo`. Use the colon.
- **Sharing a table between objects by accident.** Defaults defined as `Class.inventory = {}` are shared by every object that never sets its own. Create per-object tables in the constructor.
- **Forgetting cleanup.** An object that connects to events must disconnect them in a `destroy` method, and someone must call it. Components make that automatic.
- **Inheritance for code reuse.** If you inherit just to borrow a few functions, use a module of functions or composition instead.

## Exercises

1. Write a metatable class `Wallet` with `new(balance)`, `deposit(amount)`, `spend(amount): boolean` (refusing to go below zero) and `balance()`. Type it so that strict mode accepts it.
2. Rewrite `Wallet` as a closure object, and explain one thing each version can do that the other cannot.
3. Using composition, model a "Shield" component that absorbs damage before health does. Write `damage(target, amount)` so that it works for things with a shield, health, both or neither.
4. Write a `Spinner` component bound to the tag `Spinner` with `TagBinder`, which rotates its part with one shared `Heartbeat` connection for all spinners. Make sure `destroy` removes the spinner from the shared set.
5. Extend the round state machine with a `paused` state reachable only from `playing`, which can only return to `playing` or go to `ended`. Write two tests: one legal path and one illegal move.
