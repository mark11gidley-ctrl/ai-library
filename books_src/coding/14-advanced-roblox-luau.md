# Advanced Roblox Development with Luau

## Preface

This book takes you from someone who can ship a Roblox game to someone who can build and run a large one with a team. It is the sequel to *Building Roblox Games with Luau*, the first Roblox book in this library. That book taught Studio, Luau, remotes, saving data, monetization and publishing through one small game, Shard Rush. This book assumes all of that and goes where small games never need to go: strict types across a big codebase, files on disk with continuous integration, entity component systems, client prediction, data that must survive server crashes and trades between players, matchmaking across servers, multi-core code, and the analytics and live operations that keep a game alive after launch.

The difference between the two books is the difference between a game that works and a game that keeps working when 40,000 people play it at once, when an exploiter is probing every remote, and when five programmers are changing it every day. Almost nothing in this book is visible to players. All of it decides whether they stay.

### Who this book is for

You should be comfortable with everything in *Building Roblox Games with Luau*:

- The client-server model, `RemoteEvent` and `RemoteFunction`, and the rule that every client is untrusted.
- ModuleScripts, the service and controller pattern, and `RunContext`.
- Luau types at the level of annotations, unions, generics and `typeof`.
- DataStores with `UpdateAsync`, session locking in outline, and versioned schemas.
- Teleports, `MessagingService` and `MemoryStoreService` in outline.
- Developer products granted exactly once.

If one of those is shaky, read that chapter of the first book before the matching chapter here. Each chapter of this book names the chapter of the first book it builds on, so you always know what is assumed.

You do not need a computer science degree. Where an idea comes from outside Roblox (an entity component system, a two-phase commit, a z-test), the chapter explains it from the ground up before using it.

### Where this book sits in the library

- *Building Roblox Games with Luau* comes first. This book never repeats its explanations. It refers back to them by chapter.
- *Game AI* goes deep on pathfinding, behaviour trees and utility AI. Chapter 12 of this book runs that kind of AI on many cores with Parallel Luau.
- *Data Structures and Algorithms* explains the sparse sets, ring buffers, heaps and hash maps that Chapters 5, 7 and 10 rely on.
- *Clean Code and Software Design* covers dependency direction and module boundaries in general terms. Chapter 2 applies them to Roblox.
- *Git, the Command Line and Developer Tools* covers Git itself. Chapter 3 shows how a Roblox team uses it.
- *Game Programming Fundamentals* explains fixed time steps and interpolation. Chapter 8 builds client prediction on them.

### What you will build

The running project is **Rift Raiders**, a team extraction game. Squads of up to four players queue together, are matched with other squads, and drop into a rift: a procedurally generated zone full of hostile drones and loot crates. They fight, grab what they can carry, and race to an extraction beacon before the rift collapses. Whatever they extract goes into a persistent inventory. Items can be traded between players, sold to a shop, or crafted into gear. Seasonal events change the rules for a weekend.

Rift Raiders is designed so that every hard problem in this book has a real job to do:

| Problem | Where Rift Raiders meets it | Chapter |
| --- | --- | --- |
| Hundreds of drones and projectiles every frame | An entity component system | 5 |
| Fast movement that feels instant and still cannot be cheated | Client prediction with server authority | 7, 8 |
| Items that must never duplicate or vanish | Session locking, unique item ids and an idempotent trade ledger | 9 |
| Squads and matchmaking across thousands of servers | MemoryStore queues and sorted maps, MessagingService | 10 |
| A new zone generated in under a second | Procedural generation split across Actors | 12, 14 |
| An inventory screen with thousands of items | A declarative UI framework and virtualized lists | 13 |
| Weekend events without a new release | Experience configs and feature flags | 15 |
| Knowing whether a change made the game better | Funnels, economy events and A/B tests | 16 |

Chapter 17 brings the pieces together: a map of every system, the boot graph of every service, an end-to-end test that plays a whole rift, and the release process.

### How the code in this book was checked

Roblox code is hard to test outside Roblox, because most of it talks to the engine. This book is explicit about what was run, where:

- **Pure modules were run and tested.** Every module whose heading comment says "Runs in any Luau" uses no Roblox APIs. Those modules hold the logic that matters most: validators, the entity component system, the snapshot encoder, the prediction and reconciliation simulation, the session-locked profile store (against a fake DataStore with real `UpdateAsync` semantics), the trade ledger, the matchmaker (against a fake memory store), the procedural generators, the feature flag evaluator, the economy simulator and the statistics for A/B tests. They were run on the open-source Luau virtual machine, Luau 0.663, embedded through the `mlua` library, with the test suite built in Chapter 4. Every test in the book passes. Appendix C lists the exact count.
- **Every Luau code block was compiled.** All Luau listings in the book, including the engine code, were passed through the same Luau compiler, which catches syntax errors.
- **Engine code was not run in Studio.** Listings that use Roblox services are marked "Studio" in their heading comment. They were written against the documentation on create.roblox.com as it stood in December 2026, checked API by API, but were not run inside Roblox Studio while this book was written. Where a listing depends on a recent or unusual API, the text says so and Appendix C links the page.
- **Types were checked by reading.** Roblox's type analyzer was not run on these listings. The type annotations follow the documented rules of the new type solver, but a few may need a cast in your copy of Studio. Chapter 1 shows how to read and fix such errors.
- **Benchmark numbers are real but local.** Chapters 5 and 11 report timings measured on the open-source Luau virtual machine on a Linux server, interpreted (without native code generation) and with Luau's safe environment on, as in Roblox, so built-in functions take their optimised paths. Roblox clients run on phones, consoles and PCs with different speeds. Treat the numbers as ratios between approaches, not as promises about frame times.

### Which version of Roblox

Roblox updates the engine every week. This book was written against the documentation as it stood in December 2026. Changes it relies on:

| Change | When | Where it matters |
| --- | --- | --- |
| The new type solver is the default; user-defined type functions | 2025 | Chapter 1 |
| Require by string (`./`, `../`, `@self`, `@game`) | 2025, `@game` January 2026 | Chapters 2, 3 |
| Server authority, `RunService:BindToSimulation` and client prediction with rollback | Full release 2026 | Chapters 7, 8 |
| `UnreliableRemoteEvent` (payloads over 1,000 bytes are dropped) | 2023 | Chapters 6, 8 |
| The `buffer` type, including `readbits`, `writebits` and vector reads | 2024 to 2025 | Chapter 6 |
| `MemoryStoreHashMap` | 2024 | Chapter 10 |
| Experience configs and `ConfigService` | 2025 | Chapter 15 |
| `AnalyticsService` `Log*` methods and custom fields | 2024 to 2026 | Chapter 16 |
| Rojo 7.7 with `rojo syncback` | 2026 | Chapter 3 |
| Open Cloud place publishing and Luau execution | 2024 onward | Chapters 3, 4 |

### How the book is organised

| Part | Chapters | What it covers |
| --- | --- | --- |
| Engineering a large codebase | 1 to 4 | Strict types, architecture, the toolchain and CI, testing |
| Simulation and networking | 5 to 8 | Entity component systems, replication and bandwidth, server authority, prediction |
| Data and scale | 9 to 12 | Data that never duplicates, cross-server systems, performance, Parallel Luau |
| Content and players | 13 and 14 | Declarative UI, procedural generation |
| Running the business | 15 and 16 | Live operations, analytics, economy and monetization |
| Putting it together | 17 | The complete Rift Raiders |

### How to read it

Read Chapters 1 to 4 first, in order. They set up the types, structure and tests every later chapter uses. After that, the parts can be read in any order, with two exceptions: read Chapter 7 before Chapter 8, and Chapter 9 before Chapter 10.

Every chapter has step-by-step walkthroughs, a "Common mistakes" table drawn from bugs that real Roblox games ship with, and five exercises. Appendix A has a full, worked solution to every exercise. Appendix B is a glossary. Appendix C lists every documentation page and source used, and how each example was checked.

Code listings follow Roblox's own style: tabs for indentation, `PascalCase` for services, modules and types, `camelCase` for locals and functions. Paths like `ServerScriptService/Services/TradeService` show where an object sits in Studio's Explorer, and paths like `src/server/Services/TradeService.luau` show where the same file sits on disk once you use Rojo (Chapter 3).

## Chapter 1: Strict Luau: the type system in depth

Types are how a team of five keeps a codebase of 300 modules honest. Chapter 3 of the first book taught the type system as a tool for catching typos. This chapter treats it as a design tool: you will model a game's rules so that impossible states cannot be written down, check exhaustively that every case is handled, derive types from other types with type functions, and connect static types to runtime validation so that data from the network or a DataStore is checked once, at the edge, and trusted everywhere after.

By the end of the chapter you will have two modules Rift Raiders uses everywhere: `Result`, a typed way to return success or failure, and `Check`, a set of composable validators that turn untrusted data into typed values with exact error messages.

### 1.1 Why strict mode pays for itself in a large game

In a small game, a wrong field name shows up the first time you press Play. In a large one, the code that reads `profile.Inventory` might run only when a player opens a crate during a weekend event, three weeks after someone renamed the field to `profile.Items`. Strict mode finds that mismatch the moment it is typed, in every file that touches it.

The costs are real too. Strict code takes longer to write, some patterns that are easy in plain Lua need a cast or a redesign, and a team that half-adopts types gets the costs without the benefits. The rule that works is simple:

- **Every new module starts with `--!strict`.** No exceptions for "quick" scripts; quick scripts become permanent.
- **Shared types live in one place per domain** (Section 1.9), so a rename is one edit.
- **Untrusted data is checked at the edge and typed after that** (Section 1.8). Inside the codebase, no function re-checks types the analyzer already proved.
- **`any` is a decision, not a default.** Each use gets a comment saying why.

### 1.2 The new type solver in practice

Roblox's type checker was rewritten between 2023 and 2025. The new solver became the default in 2025 and is what Studio and `luau-lsp` use today. For most code the difference is invisible. Where you notice it:

- **Refinement is more precise.** After `if typeof(x) == "string" then`, the new solver narrows `x` in more places, including inside closures created in that branch and after early returns.
- **Inference of locals is broader.** A local initialised with `nil` and assigned later gets the union of everything assigned to it, rather than being stuck as `nil`.
- **Type functions exist.** Built-in ones such as `keyof<T>` and `index<T, K>` (Section 1.5) and user-defined ones written in Luau itself (Section 1.6).
- **Read-only and write-only properties exist** (Section 1.4).
- **Some old casts become errors.** The old solver accepted a few unsound casts. If a cast from the old days now fails, the usual fix is to cast through `any`, which makes the escape hatch visible.

A practical habit: when an error message surprises you, hover over the variable in the script editor (or in VS Code with `luau-lsp`) to see the type the solver inferred. Most confusing errors come from an inferred type that is wider or narrower than you assumed, not from the line the error points at.

### 1.3 Modelling states that cannot be wrong

The most valuable thing types do in game code is make illegal states unrepresentable. Consider a rift run's state. A first attempt often looks like this:

```luau
--!strict
-- A tempting but loose design. Do not copy.
type RunState = {
	phase: string, -- "waiting", "dropping", "active", "extracting", "ended"
	startedAt: number?,
	beaconPosition: Vector3?,
	extractedPlayers: { Player }?,
	endReason: string?,
}
```

Every field is optional, so nothing stops code from creating a run that is `"waiting"` with an `endReason`, or `"active"` with no `startedAt`. Each reader has to check each field. Instead, give each phase only the fields it has, and tag them with a singleton type:

```luau
--!strict
type Waiting = { phase: "waiting", squadIds: { number } }
type Active = { phase: "active", squadIds: { number }, startedAt: number, collapseAt: number }
type Extracting = {
	phase: "extracting",
	squadIds: { number },
	startedAt: number,
	collapseAt: number,
	beaconPosition: Vector3,
	extracted: { [number]: true },
}
type Ended = { phase: "ended", reason: "collapsed" | "allExtracted" | "abandoned", endedAt: number }

export type RunState = Waiting | Active | Extracting | Ended

local function timeLeft(state: RunState, now: number): number?
	if state.phase == "active" or state.phase == "extracting" then
		-- Refined: state is Active | Extracting, both have collapseAt.
		return math.max(0, state.collapseAt - now)
	end
	return nil
end
```

Inside the `if`, the solver knows `state` is `Active | Extracting`, both of which have `collapseAt`, so the access type-checks. Outside it, `state.collapseAt` is an error. A transition function now has to build a complete new state:

```luau
local function beginExtraction(state: Active, beacon: Vector3): Extracting
	return {
		phase = "extracting",
		squadIds = state.squadIds,
		startedAt = state.startedAt,
		collapseAt = state.collapseAt,
		beaconPosition = beacon,
		extracted = {},
	}
end
```

Leave out `beaconPosition` and the analyzer refuses the return value. This is the "state machine as data" idea from Chapter 4 of the first book, with the compiler enforcing it.

#### Exhaustive handling

When a new phase is added, every function that branches on `phase` should be revisited. Luau has no built-in exhaustive `match`, but the `never` type gives you one. After you have handled every case, the remaining type is `never`. Passing it to a function that only accepts `never` type-checks; if a case is missing, the leftover type is not `never` and the call is an error:

```luau
local function assertNever(value: never): never
	error("unhandled case: " .. tostring(value))
end

local function describe(state: RunState): string
	if state.phase == "waiting" then
		return "Waiting for squads"
	elseif state.phase == "active" then
		return "In the rift"
	elseif state.phase == "extracting" then
		return "Beacon is live"
	elseif state.phase == "ended" then
		return "Run over: " .. state.reason
	end
	return assertNever(state)
end
```

Add a `Paused` variant to `RunState` and `describe` stops type-checking until you handle it. The runtime `error` is a second line of defence for data that bypassed the types, such as a corrupted save.

### 1.4 Read-only and write-only properties

The new solver lets a table type mark a property as readable only, or writable only, with the `read` and `write` keywords:

```luau
--!strict
export type PlayerView = {
	read userId: number,
	read displayName: string,
	level: number, -- readable and writable
}

local function promote(view: PlayerView)
	view.level += 1 -- fine
	view.userId = 0 -- type error: userId is read-only
end
```

`read` does not make the table immutable at runtime. It is a promise about what code that receives this type may do. Use it on types you hand to other systems: the UI receives a `PlayerView` and cannot write `userId` back by accident. For runtime immutability, `table.freeze` still exists, and the two combine well: freeze configuration tables at load, and type them with `read` fields so the analyzer catches writes before the runtime does.

A function that accepts `{ read level: number }` also accepts a `{ level: number }`, because a readable-and-writable property can be used wherever only reading is needed. The reverse is not allowed. This is the variance rule: read-only properties are covariant, so `{ read pet: Dog }` can be passed where `{ read pet: Animal }` is expected, which was unsound and therefore forbidden for ordinary mutable properties.

### 1.5 Built-in type functions

Type functions compute a type from other types. The new solver ships several built in. The ones you will use most:

| Type function | Gives you | Example |
| --- | --- | --- |
| `keyof<T>` | A union of the string singleton types of `T`'s property names | `keyof<{ x: number, y: number }>` is `"x" \| "y"` |
| `rawkeyof<T>` | The same, ignoring a metatable's `__index` | Useful for class instances |
| `index<T, K>` | The type of property `K` of `T` | `index<Profile, "coins">` is `number` |
| `rawget<T, K>` | The same, ignoring `__index` | |
| `typeof(expr)` | The type of a runtime expression | `typeof(DEFAULT_PROFILE)` |
| `getmetatable<T>` and `setmetatable<T, M>` | Metatable types | Class typing in Section 1.7 |

A common use of `keyof` and `index` is a type-safe settings accessor:

```luau
--!strict
type Settings = { musicVolume: number, showDamageNumbers: boolean, crosshair: "dot" | "cross" }

local settings: Settings = { musicVolume = 0.6, showDamageNumbers = true, crosshair = "dot" }

local function get<K>(key: K & keyof<Settings>): index<Settings, K>
	return (settings :: any)[key]
end

local volume = get("musicVolume") -- number
local style = get("crosshair") -- "dot" | "cross"
-- get("volume") -- type error: "volume" is not a key of Settings
```

The cast through `any` inside `get` is the honest admission that indexing with a generic key is beyond what the solver can prove; the signature is what callers rely on. Keep such casts inside small, well-tested functions.

### 1.6 User-defined type functions

You can write your own type functions in Luau. They run inside the analyzer, not in the game, and they receive and return types, using the `types` library. A type function is declared with `type function`:

```luau
--!strict
-- Makes every property of a table type optional, like TypeScript's Partial.
type function Partial(tbl)
	if not tbl:is("table") then
		error("Partial expects a table type")
	end
	local out = types.newtable()
	for key, prop in tbl:properties() do
		local valueType = prop.read or prop.write
		out:setproperty(key, types.optional(valueType))
	end
	return out
end

type Loadout = { primary: string, secondary: string, gadget: string }
type LoadoutPatch = Partial<Loadout> -- { primary: string?, secondary: string?, gadget: string? }

local function applyPatch(current: Loadout, patch: LoadoutPatch): Loadout
	return {
		primary = patch.primary or current.primary,
		secondary = patch.secondary or current.secondary,
		gadget = patch.gadget or current.gadget,
	}
end
```

What happens, step by step:

1. `tbl` is a value representing the type `Loadout`. `tbl:is("table")` checks its kind.
2. `tbl:properties()` returns a map from each key (a string singleton type) to a table with `read` and `write` types.
3. `types.newtable()` creates an empty table type, and `setproperty` adds each key with `types.optional(...)` of its type.
4. The returned type becomes `LoadoutPatch`.

Type functions cannot see your script's locals or runtime functions. They run in a sandbox with a small standard library (`string`, `table`, `math`, `buffer` and a few globals). They are powerful, and that is the danger: a clever type function is hard for a teammate to read. Use them to remove real repetition, such as deriving a patch type, a read-only view or a network payload from one source type, and keep each one short and commented.

A second useful one makes a read-only view of a type, which is exactly what you hand to UI code:

```luau
--!strict
type function ReadOnly(tbl)
	local out = types.newtable()
	for key, prop in tbl:properties() do
		out:setreadproperty(key, prop.read or prop.write)
	end
	return out
end

type Profile = { coins: number, level: number }
type ProfileView = ReadOnly<Profile> -- { read coins: number, read level: number }
```

### 1.7 Typing classes in the new solver

The first book typed metatable classes with `typeof(setmetatable(...))`. With the new solver, the clearest pattern separates the instance fields from the methods and joins them with the built-in `setmetatable` type function:

```luau
--!strict
type CooldownFields = { duration: number, readyAt: number }

local Cooldown = {}
Cooldown.__index = Cooldown

export type Cooldown = setmetatable<CooldownFields, typeof(Cooldown)>

function Cooldown.new(duration: number): Cooldown
	return setmetatable({ duration = duration, readyAt = 0 }, Cooldown)
end

function Cooldown.tryUse(self: Cooldown, now: number): boolean
	if now < self.readyAt then
		return false
	end
	self.readyAt = now + self.duration
	return true
end

return Cooldown
```

Annotating `self: Cooldown` explicitly on each method avoids a class of confusing errors where the solver infers `self` from the first call it sees. It also documents the method for readers.

### 1.8 Types at the edge: validating untrusted data

Static types describe what your code believes. Data from a `RemoteEvent`, a DataStore, `HttpService` or a config value is not covered by those beliefs: an exploiter can send `{ count = 0/0 }`, an old save can be missing a field, and a config can hold a typo. The pattern that keeps a large codebase sane is:

1. **Check once, at the edge.** The remote handler, the profile loader or the config reader validates the raw value.
2. **Produce a new, typed value.** The checker returns a copy with only the expected fields, so extra fields an exploiter added never travel further.
3. **Trust the type inside.** Code past the edge never re-checks.

Rift Raiders does this with a small combinator library, `Check`. Each checker is a function from any value to `(true, value)` or `(false, message)`. Combinators such as `Check.struct` and `Check.array` build bigger checkers from smaller ones, and `Check.compile` turns a checker into a function returning a typed value or an error message with the exact path that failed.

```luau
--!strict
-- Check: composable runtime validators for untrusted data.
-- Each checker takes any value and returns (true, value) or (false, message).
-- Runs in any Luau.

export type Checker<T> = (value: any, path: string?) -> (boolean, any)

local Check = {}

local function where(path: string?): string
	return if path then path .. ": " else ""
end

local function describe(v: any): string
	local t = typeof(v)
	if t == "number" and v ~= v then
		return "NaN"
	end
	return t
end

function Check.number(min: number?, max: number?): Checker<number>
	return function(v, path)
		if type(v) ~= "number" or v ~= v or v == math.huge or v == -math.huge then
			return false, where(path) .. "expected finite number, got " .. describe(v)
		end
		if min and v < min then
			return false, where(path) .. "expected at least " .. min .. ", got " .. v
		end
		if max and v > max then
			return false, where(path) .. "expected at most " .. max .. ", got " .. v
		end
		return true, v
	end
end

function Check.integer(min: number?, max: number?): Checker<number>
	local base = Check.number(min, max)
	return function(v, path)
		local ok, res = base(v, path)
		if not ok then
			return false, res
		end
		if v % 1 ~= 0 then
			return false, where(path) .. "expected integer, got " .. v
		end
		return true, v
	end
end

function Check.string(maxLength: number?): Checker<string>
	return function(v, path)
		if type(v) ~= "string" then
			return false, where(path) .. "expected string, got " .. describe(v)
		end
		if maxLength and #v > maxLength then
			return false, where(path) .. "string longer than " .. maxLength
		end
		if utf8.len(v) == nil then
			return false, where(path) .. "string is not valid UTF-8"
		end
		return true, v
	end
end

function Check.boolean(): Checker<boolean>
	return function(v, path)
		if type(v) ~= "boolean" then
			return false, where(path) .. "expected boolean, got " .. describe(v)
		end
		return true, v
	end
end

-- One of a fixed set of string values.
function Check.literal(...: string): Checker<string>
	local allowed = {}
	for _, s in { ... } do
		allowed[s] = true
	end
	return function(v, path)
		if type(v) ~= "string" or not allowed[v] then
			return false, where(path) .. "unexpected value " .. tostring(v)
		end
		return true, v
	end
end

function Check.optional<T>(inner: Checker<T>): Checker<T?>
	return function(v, path)
		if v == nil then
			return true, nil
		end
		return inner(v, path)
	end
end

-- An array with at most maxCount elements, each passing inner.
function Check.array<T>(inner: Checker<T>, maxCount: number): Checker<{ T }>
	return function(v, path)
		if type(v) ~= "table" then
			return false, where(path) .. "expected array, got " .. describe(v)
		end
		local count = 0
		for k in v do
			count += 1
			if type(k) ~= "number" or k % 1 ~= 0 or k < 1 then
				return false, where(path) .. "array has a non-integer key"
			end
		end
		if count ~= #v then
			return false, where(path) .. "array has holes"
		end
		if count > maxCount then
			return false, where(path) .. "array longer than " .. maxCount
		end
		local out = table.create(count)
		for i = 1, count do
			local ok, res = inner(v[i], (path or "value") .. "[" .. i .. "]")
			if not ok then
				return false, res
			end
			out[i] = res
		end
		return true, out
	end
end

-- A table with exactly these fields. Unknown fields are rejected.
function Check.struct(shape: { [string]: Checker<any> }): Checker<{ [string]: any }>
	-- Sorted once, so fields are always checked (and errors reported) in the same order.
	local keys = {}
	for key in shape do
		table.insert(keys, key)
	end
	table.sort(keys)
	return function(v, path)
		if type(v) ~= "table" then
			return false, where(path) .. "expected table, got " .. describe(v)
		end
		for k in v do
			if type(k) ~= "string" or shape[k] == nil then
				return false, where(path) .. "unexpected field " .. tostring(k)
			end
		end
		local out = {}
		for _, key in keys do
			local ok, res = shape[key](v[key], (if path then path .. "." else "") .. key)
			if not ok then
				return false, res
			end
			out[key] = res
		end
		return true, out
	end
end

-- Builds a function that validates and returns a typed value or nil plus a message.
function Check.compile<T>(checker: Checker<T>, rootName: string): (any) -> (T?, string?)
	return function(v)
		local ok, res = checker(v, rootName)
		if ok then
			return res :: T, nil
		end
		return nil, res :: string
	end
end

return Check
```

Some details that matter more than they look:

- **NaN and infinity are rejected.** `0/0` is a number in Luau, compares unequal to itself and poisons every calculation it touches. An exploiter who sends `NaN` as a trade count can break comparisons such as `count > 0`. `Check.number` refuses it.
- **Arrays are checked for holes and length before their elements.** Counting keys first means a table with a million entries is rejected after one pass rather than after validating a million items.
- **`struct` rejects unknown fields and copies known ones.** The returned table is new, so code downstream never holds the exploiter's table, which might carry a metatable or be modified later.
- **Strings are checked for valid UTF-8.** Invalid byte sequences can break text rendering and filtering.

Using it at a remote boundary looks like this:

```luau
--!strict
-- ServerScriptService/Services/TradeService (Studio)
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Check = require(ReplicatedStorage.Shared.Check)

export type TradeOffer = {
	partnerId: number,
	items: { { id: string, count: number } },
	note: string?,
}

local parseOffer = Check.compile(
	Check.struct({
		partnerId = Check.integer(1),
		items = Check.array(Check.struct({ id = Check.string(36), count = Check.integer(1, 999) }), 20),
		note = Check.optional(Check.string(100)),
	}),
	"offer"
) :: (any) -> (TradeOffer?, string?)

ReplicatedStorage.Remotes.OfferTrade.OnServerEvent:Connect(function(player: Player, raw: unknown)
	local offer, err = parseOffer(raw)
	if not offer then
		warn(`rejected trade offer from {player.UserId}: {err}`)
		return
	end
	-- From here on, offer is a TradeOffer. No more type checks.
end)
```

The tests for `Check` (written with the test framework of Chapter 4) show the exact messages:

```luau
local Spec = require("./Spec")
local Check = require("./Check")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

local parseTrade = Check.compile(
	Check.struct({
		partnerId = Check.integer(1),
		items = Check.array(Check.struct({ id = Check.string(36), count = Check.integer(1, 999) }), 20),
		note = Check.optional(Check.string(100)),
	}),
	"trade"
)

describe("Check", function()
	it("accepts a valid payload and copies it", function()
		local input = { partnerId = 42, items = { { id = "a1", count = 3 } } }
		local trade, err = parseTrade(input)
		expect(err).toBeNil()
		expect(trade).toEqual(input)
		expect(trade == input).toBe(false)
	end)
	it("rejects NaN and infinity", function()
		local _, err = parseTrade({ partnerId = 0 / 0, items = {} })
		expect(err).toBe("trade.partnerId: expected finite number, got NaN")
		_, err = parseTrade({ partnerId = math.huge, items = {} })
		expect(err).toBe("trade.partnerId: expected finite number, got number")
	end)
	it("reports the path of a nested failure", function()
		local _, err = parseTrade({ partnerId = 7, items = { { id = "a", count = 1 }, { id = "b", count = 1.5 } } })
		expect(err).toBe("trade.items[2].count: expected integer, got 1.5")
	end)
	it("rejects unknown fields", function()
		local _, err = parseTrade({ partnerId = 7, items = {}, admin = true })
		expect(err).toBe("trade: unexpected field admin")
	end)
	it("rejects arrays with holes and oversize arrays", function()
		local _, err = parseTrade({ partnerId = 7, items = { [1] = { id = "a", count = 1 }, [3] = { id = "c", count = 1 } } })
		expect(err).toBe("trade.items: array has holes")
		local many = {}
		for i = 1, 21 do
			many[i] = { id = "x", count = 1 }
		end
		_, err = parseTrade({ partnerId = 7, items = many })
		expect(err).toBe("trade.items: array longer than 20")
	end)
	it("rejects invalid UTF-8", function()
		local _, err = parseTrade({ partnerId = 7, items = {}, note = "\255\254" })
		expect(err).toBe("trade.note: string is not valid UTF-8")
	end)
	it("checks literals", function()
		local mode = Check.literal("solo", "duo", "squad")
		expect((mode("duo"))).toBe(true)
		local ok, msg = mode("admin")
		expect(ok).toBe(false)
		expect(msg).toBe("unexpected value admin")
	end)
end)
Spec.run()
```

All seven tests pass on the Luau virtual machine.

### 1.9 Errors as values: the Result type

Most Roblox APIs signal failure by throwing, and most game code catches with `pcall`. That works, but a thrown error carries no type, and a function's signature does not tell callers it can fail. For domain logic, where failure is expected (a trade the partner cannot afford, a crate that is already open), returning failure as a value is clearer. `Result` is a tagged union with a few helpers:

```luau
--!strict
-- Result: success or failure as a value, with helpers.
-- Runs in any Luau.

export type Result<T, E> = { ok: true, value: T } | { ok: false, err: E }

local Result = {}

function Result.ok<T>(value: T): { ok: true, value: T }
	return { ok = true, value = value }
end

function Result.err<E>(err: E): { ok: false, err: E }
	return { ok = false, err = err }
end

-- Calls fn in protected mode and turns a thrown error into an err result.
function Result.try<T>(fn: () -> T): Result<T, string>
	local ok, valueOrErr = pcall(fn)
	if ok then
		return { ok = true, value = valueOrErr }
	end
	return { ok = false, err = tostring(valueOrErr) }
end

-- Applies fn to the value of an ok result; passes errors through.
function Result.map<T, U, E>(r: Result<T, E>, fn: (T) -> U): Result<U, E>
	if r.ok then
		return { ok = true, value = fn(r.value) }
	end
	return r
end

-- Chains a step that can itself fail.
function Result.andThen<T, U, E>(r: Result<T, E>, fn: (T) -> Result<U, E>): Result<U, E>
	if r.ok then
		return fn(r.value)
	end
	return r
end

function Result.unwrapOr<T, E>(r: Result<T, E>, default: T): T
	if r.ok then
		return r.value
	end
	return default
end

return Result
```

Because `ok` is a singleton boolean (`true` or `false`), checking `if r.ok then` refines `r` to the success variant, where `r.value` exists, and the `else` branch to the failure variant, where `r.err` exists. A function returning `Result<Trade, TradeError>` tells every caller, in its signature, that it can fail and how.

Use `Result` for expected failures in your own logic, and keep `pcall` for engine calls that throw, converting at the boundary with `Result.try`. Do not wrap everything: a `Result` returned from a function that cannot fail is noise.

### 1.10 Where shared types live

In a large project, types are as much an interface as functions. Rift Raiders keeps them in one module per domain under `ReplicatedStorage/Shared/Types`, which contains only `export type` declarations and returns an empty table:

```luau
--!strict
-- ReplicatedStorage/Shared/Types/Inventory (Runs in any Luau)
export type ItemId = string -- a GUID, created by the server only
export type ItemKind = "weapon" | "armor" | "gadget" | "material" | "cosmetic"

export type Item = {
	id: ItemId,
	kind: ItemKind,
	defId: string, -- which definition in the item catalogue
	count: number,
	attributes: { [string]: number }?,
}

export type Inventory = {
	items: { [ItemId]: Item },
	capacity: number,
}

return {}
```

Other modules import the types with `local InventoryTypes = require(path.to.Types.Inventory)` and write `InventoryTypes.Item`. Because the module has no runtime code, requiring it costs nothing, and it never creates a dependency cycle: types-only modules depend on nothing.

Three rules keep these modules useful:

- **Server-only fields stay out of shared types.** If the server tracks an item's origin for fraud detection, that lives in a server-only type that extends the shared one.
- **Network payloads get their own types.** What crosses a remote (`TradeOfferPayload`) is not the same as the domain object (`Trade`). Keeping them separate stops a refactor of one from silently changing the other.
- **Version persistent types.** Saved data has a schema version (Chapter 9). The type for the current version is `ProfileV7`, with an alias `Profile = ProfileV7`, so migration code can name old shapes.

### 1.11 Project-wide type settings with `.luaurc`

Once your code lives on disk (Chapter 3), a `.luaurc` file at the project root sets the type-checking mode and lint rules for every file below it. `luau-lsp` and the Luau command-line tools both read it:

```json
{
	"languageMode": "strict",
	"lint": { "*": true, "LocalShadow": false },
	"lintErrors": true,
	"typeErrors": true
}
```

- `languageMode` sets the default for files without a `--!strict` or `--!nonstrict` comment. Setting it to `strict` means a forgotten comment no longer weakens a file.
- `lint` enables lint warnings. `"*": true` turns on all of them; individual rules can be switched off when they fight your style.
- `lintErrors` and `typeErrors` make warnings and type errors fail the command-line check, which is what CI uses (Chapter 3).

Studio itself does not read `.luaurc`; inside Studio, the `--!strict` comment at the top of each script still decides. Keep the comment in every file so behaviour matches in both places.

### 1.12 Reading hard type errors

Strict mode produces long error messages. A method that works on all of them:

1. **Read the last line first.** Long messages usually say "type A could not be converted into type B" and then explain why, deepest reason last. The last line names the actual field or argument.
2. **Hover over both sides.** Check what the solver inferred for each. Often a table literal was inferred with a wider type than you meant, such as `string` instead of `"active"`.
3. **Annotate the local.** Writing `local state: Active = { ... }` moves the error to the exact field that does not match, instead of to a distant call.
4. **Shrink the case.** Copy the failing code into a new script and cut until the error disappears. The last thing cut is the cause.
5. **Cast at boundaries only.** If you must use `:: any`, do it where untrusted data enters, next to the runtime check that makes it safe.

Two errors you will meet often:

- *"Type 'string' could not be converted into '"active" | "ended"'"*: a string was inferred where a singleton was needed. Annotate the table or the field.
- *"Key 'x' not found in table"* on a union: you accessed a field that exists on only some variants. Refine first with an `if` on the tag.

### 1.13 Native code and types

Luau can compile functions to native machine code. A script opts in with `--!native` at the top, or a single function with the `@native` attribute. Native code runs faster for numeric and buffer-heavy work, and type annotations help it: a parameter annotated `vector`, `buffer` or `number` lets the compiler generate specialised code instead of checking types at runtime. Chapter 11 measures when this matters and when it does not. The short version: native code helps tight loops over numbers, such as noise generation or physics maths, and does little for code that mostly calls engine APIs.

### 1.14 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| A state table where every field is optional | Every reader must check every field; impossible combinations get written | Tagged union with one variant per state (Section 1.3) |
| Trusting a remote argument because it is annotated | Annotations on `OnServerEvent` parameters are not checked at runtime | Type the parameter `unknown`, validate with `Check`, then use the typed result |
| Accepting `NaN` | Comparisons with `NaN` are always false, so `count > 0` and `count <= max` both fail and checks are bypassed | Reject non-finite numbers at the edge |
| `:: any` scattered through gameplay code | Type errors are hidden, not fixed | Cast only at boundaries, next to a runtime check |
| Shared types that include server-only fields | Clients learn about server internals; refactors leak across the boundary | Separate shared, server and payload types |
| Clever type functions nobody can read | The next person deletes or breaks them | Keep each short, commented and covered by a usage example |
| Forgetting `--!strict` in one file | That file silently opts out | `.luaurc` with `languageMode: strict`, plus the comment |

### Exercises

1. **Tagged state for a crate.** A loot crate can be `sealed`, `opening` (with a `finishesAt` time and the `openerId`), `open` (with a list of item definition ids) or `looted`. Write the `CrateState` type and a function `tick(state, now)` that moves `opening` to `open` when the time passes. Use `assertNever` to make it exhaustive.
2. **A `Check.map` combinator.** Write `Check.map(keyChecker, valueChecker, maxCount)` that validates a dictionary such as `{ [string]: number }`. It must reject non-matching keys, more than `maxCount` entries and any failing value, with a path like `prices["sword"]`. Write three tests.
3. **`Check.union`.** Write `Check.union(...)` that accepts a value if any one of the given checkers accepts it, and returns a message listing every failure if none does. Use it to validate a `{ kind: "move", to: Vector } | { kind: "ping" }` style message (use plain tables with `x`, `y`, `z` numbers for the vector so it runs outside Roblox).
4. **A typed event map.** Using `keyof` and `index`, write the type of a function `fire<K>(event: K & keyof<Events>, payload: index<Events, K>)` for an `Events` type with three events, and explain in two sentences what the analyzer catches that a plain `(string, any)` signature would not.
5. **Result pipelines.** Write `Result.all(results)` that returns `ok` with an array of values when every result is ok, or the first error otherwise. Test it with an empty array, all ok, and a failure in the middle.

## Chapter 2: Architecting a large Roblox codebase

A large game is not a small game with more files. Past roughly a hundred modules, the shape of the code starts to matter more than any single file in it: which modules may call which, in what order things start, where state lives and who cleans it up. This chapter gives Rift Raiders a shape that five programmers can work in at once without stepping on each other. It builds on the service and controller pattern from Chapter 6 of the first book and replaces its "require everything and hope" start-up with a loader that knows the dependency graph.

### 2.1 How Roblox codebases go wrong

Almost every large Roblox project that gets into trouble does so in the same few ways:

- **The god service.** `GameService` starts as round logic and ends up owning data, shops, matchmaking and chat, at 4,000 lines. Every change touches it, so every change conflicts.
- **Hidden start-up order.** Service A reads something Service B sets up in its `init`, and it works only because `require` happened to run B first. Rename a folder and the order changes.
- **Cycles.** The shop needs the inventory to grant items, the inventory needs the shop to price them, and both `require` each other at the top. Luau's `require` returns a half-built table in a cycle, which fails in confusing ways.
- **Engine calls everywhere.** `DataStoreService` is called from thirty places, so nothing can be tested without Studio, and nobody knows the total request budget.
- **Leaks by forgetting.** Each feature connects to `Players.PlayerRemoving` on its own and forgets to disconnect something. Server memory grows until the server is restarted.

Each problem has a structural fix. The rest of this chapter builds them.

### 2.2 Layers and the direction of dependencies

Divide the code into layers, and allow dependencies to point in one direction only:

| Layer | Contains | May depend on | Example in Rift Raiders |
| --- | --- | --- | --- |
| Shared core | Pure rules, data definitions, types, validators | Nothing outside the core | Damage formulas, item catalogue, `Check`, `Result` |
| Domain services | Game logic that holds state | Shared core, other services (declared) | `InventoryService`, `TradeService`, `RiftService` |
| Adapters | Thin wrappers around Roblox APIs | The engine | `DataStoreAdapter`, `MemoryStoreAdapter`, `Clock` |
| Entry points | Scripts that boot the server and client | Everything above | `ServerMain`, `ClientMain` |

The single most useful rule is that **the shared core never calls the engine**. Damage maths, loot rolling, trade validation and the economy model are plain Luau functions of plain data. That makes them testable outside Studio (Chapter 4), reusable on client and server, and safe to run in parallel (Chapter 12).

This is sometimes called "functional core, imperative shell": a pure centre that decides what should happen, surrounded by a thin layer that makes it happen in the world. In Roblox terms, `RiftRules.shouldCollapse(state, now)` decides, and `RiftService` calls it every second and destroys the map when it says yes.

### 2.3 The Rift Raiders layout

On disk (with Rojo, Chapter 3) and in Studio, Rift Raiders is laid out like this:

```text
src/
  shared/                     -> ReplicatedStorage/Shared
    Types/                    types-only modules (Chapter 1)
    Rules/                    pure game rules: Damage, Loot, Economy, RiftRules
    Data/                     item catalogue, drone definitions, zone themes
    Util/                     Check, Result, Scope, Signal, Spec
    Net/                      remote definitions and packet encoders (Chapter 6)
  server/                     -> ServerScriptService/Server
    Services/                 one folder per domain service
      Profile/
      Inventory/
      Trade/
      Matchmaking/
      Rift/
    Adapters/                 DataStoreAdapter, MemoryStoreAdapter, Clock
    ServerMain.server.luau    the only server Script
  client/                     -> StarterPlayer/StarterPlayerScripts/Client
    Controllers/              Input, Camera, Hud, Inventory UI
    ClientMain.client.luau    the only client Script
tests/                        -> ServerStorage/Tests (never shipped to clients)
```

Two details are deliberate. First, there is **one entry Script per side**. Every other piece of code is a ModuleScript that the entry point loads, so start-up order is decided in one place. Second, **tests live in `ServerStorage`**, which clients cannot see, so test code and fixtures never leak.

### 2.4 Services with declared dependencies

A service in Rift Raiders is a table with a name, a list of the services it depends on, and two optional lifecycle functions:

- `init(self, deps)` runs once, in dependency order. It receives its dependencies as a table, sets up state and connects events. **It must not yield.**
- `start(self)` runs after every `init` has finished. It may yield, for example to load data or wait for players.

The two phases solve the hidden-order problem. During `init`, a service may rely on every dependency's `init` having finished, because the loader sorts them. During `start`, every service in the game is initialised, so any service may call any other.

The loader sorts services so that each comes after its dependencies, detects cycles and missing dependencies with a clear message, and isolates failures so that one broken service does not stop the whole server:

```luau
--!strict
-- Loader: starts services in dependency order with two phases.
-- Phase 1 (init) runs in order and must not yield. Phase 2 (start) runs
-- each service in its own thread, so one slow start does not block others.
-- Runs in any Luau.

export type Service = {
	name: string,
	dependencies: { string }?,
	init: ((self: any, deps: { [string]: any }) -> ())?,
	start: ((self: any) -> ())?,
}

export type LoadReport = {
	order: { string },
	failed: { [string]: string },
}

local Loader = {}

-- Returns the services in an order where each comes after its dependencies.
-- Errors with the cycle path if there is a cycle, or names a missing dependency.
function Loader.sort(services: { Service }): { Service }
	local byName: { [string]: Service } = {}
	for _, s in services do
		assert(byName[s.name] == nil, "duplicate service " .. s.name)
		byName[s.name] = s
	end

	local order: { Service } = {}
	local state: { [string]: "visiting" | "done" } = {}
	local stack: { string } = {}

	local function visit(name: string)
		if state[name] == "done" then
			return
		end
		if state[name] == "visiting" then
			local start = table.find(stack, name) :: number
			local cycle = table.move(stack, start, #stack, 1, {})
			table.insert(cycle, name)
			error("dependency cycle: " .. table.concat(cycle, " -> "), 0)
		end
		local service = byName[name]
		if not service then
			error("missing dependency: " .. name .. " (needed by " .. (stack[#stack] or "?") .. ")", 0)
		end
		state[name] = "visiting"
		table.insert(stack, name)
		local deps = table.clone(service.dependencies or {})
		table.sort(deps)
		for _, dep in deps do
			visit(dep)
		end
		table.remove(stack)
		state[name] = "done"
		table.insert(order, service)
	end

	-- Visit in name order so the result does not depend on table iteration order.
	local names = {}
	for name in byName do
		table.insert(names, name)
	end
	table.sort(names)
	for _, name in names do
		visit(name)
	end
	return order
end

-- Runs init in dependency order, then start for each service whose init
-- and dependencies succeeded. A failed service is reported, not fatal, and
-- services that depend on it are skipped.
-- spawn defaults to task.spawn in Roblox; tests pass a synchronous version.
function Loader.boot(services: { Service }, spawn: ((() -> ()) -> ())?): LoadReport
	local ordered = Loader.sort(services)
	local report: LoadReport = { order = {}, failed = {} }
	local instances: { [string]: Service } = {}
	local run = spawn or (task :: any).spawn

	for _, service in ordered do
		local deps: { [string]: any } = {}
		local blockedBy: string? = nil
		for _, depName in service.dependencies or {} do
			if report.failed[depName] then
				blockedBy = depName
				break
			end
			deps[depName] = instances[depName]
		end
		if blockedBy then
			report.failed[service.name] = "skipped: dependency " .. blockedBy .. " failed"
			continue
		end
		if service.init then
			local ok, err = pcall(service.init, service, deps)
			if not ok then
				report.failed[service.name] = "init failed: " .. tostring(err)
				continue
			end
		end
		instances[service.name] = service
		table.insert(report.order, service.name)
	end

	for _, name in report.order do
		local service = instances[name]
		if service.start then
			run(function()
				local ok, err = pcall(service.start :: any, service)
				if not ok then
					report.failed[name] = "start failed: " .. tostring(err)
				end
			end)
		end
	end
	return report
end

return Loader
```

Step by step, `Loader.sort` is a depth-first topological sort:

1. It indexes services by name and refuses duplicates.
2. It visits each service in name order. Visiting a service first visits its dependencies, then appends the service to the output.
3. A service marked `"visiting"` that is reached again means a cycle. The loader cuts the cycle out of the current path and reports it, for example `dependency cycle: Shop -> Inventory -> Shop`.
4. Sorting names before visiting makes the order deterministic. Two servers, or two developers' machines, always boot in the same order, so an order bug cannot hide on one machine.

`Loader.boot` then runs `init` for each service in that order inside `pcall`. A failing service is recorded, and anything that depends on it is skipped with a message naming the cause. Services that do not depend on it still start. In a live game this is the difference between "the shop is broken on one server" and "the server is broken".

The tests show each behaviour:

```luau
local Spec = require("./Spec")
local Loader = require("./Loader")
local Scope = require("./Scope")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect
local function sync(f) f() end
local function names(list) local out = {} for i, s in list do out[i] = s.name end return out end

describe("Loader.sort", function()
	it("puts dependencies first, deterministically", function()
		local order = Loader.sort({
			{ name = "Trade", dependencies = { "Inventory", "Profile" } },
			{ name = "Inventory", dependencies = { "Profile" } },
			{ name = "Profile" },
			{ name = "Analytics" },
		})
		expect(names(order)).toEqual({ "Analytics", "Profile", "Inventory", "Trade" })
	end)
	it("reports a cycle with its path", function()
		expect(function()
			Loader.sort({
				{ name = "A", dependencies = { "B" } },
				{ name = "B", dependencies = { "C" } },
				{ name = "C", dependencies = { "A" } },
			})
		end).toThrow("dependency cycle: A -> B -> C -> A")
	end)
	it("names a missing dependency and who needs it", function()
		expect(function()
			Loader.sort({ { name = "Shop", dependencies = { "Wallet" } } })
		end).toThrow("missing dependency: Wallet (needed by Shop)")
	end)
end)

describe("Loader.boot", function()
	it("passes dependencies to init and starts in order", function()
		local log = {}
		local profile = { name = "Profile", value = 7 }
		function profile:init() table.insert(log, "init Profile") end
		function profile:start() table.insert(log, "start Profile") end
		local inv = { name = "Inventory", dependencies = { "Profile" } }
		function inv:init(deps) table.insert(log, "init Inventory sees " .. deps.Profile.value) end
		function inv:start() table.insert(log, "start Inventory") end
		local report = Loader.boot({ inv, profile }, sync)
		expect(log).toEqual({ "init Profile", "init Inventory sees 7", "start Profile", "start Inventory" })
		expect(report.failed).toEqual({})
	end)
	it("skips dependents of a failed service but runs the rest", function()
		local broken = { name = "Profile" }
		function broken:init() error("datastore offline", 0) end
		local report = Loader.boot({
			broken,
			{ name = "Inventory", dependencies = { "Profile" } },
			{ name = "Music" },
		}, sync)
		expect(report.order).toEqual({ "Music" })
		expect(report.failed.Profile).toBe("init failed: datastore offline")
		expect(report.failed.Inventory).toBe("skipped: dependency Profile failed")
	end)
	it("records a failed start without stopping other starts", function()
		local a = { name = "A" }
		function a:start() error("boom", 0) end
		local started = false
		local b = { name = "B" }
		function b:start() started = true end
		local report = Loader.boot({ a, b }, sync)
		expect(report.failed.A).toBe("start failed: boom")
		expect(started).toBe(true)
	end)
end)

describe("Scope", function()
	it("cleans newest first and only once", function()
		local log = {}
		local s = Scope.new()
		s:add(function() table.insert(log, 1) end)
		s:add({ Disconnect = function() table.insert(log, 2) end })
		s:add({ Destroy = function() table.insert(log, 3) end })
		s:close()
		s:close()
		expect(log).toEqual({ 3, 2, 1 })
	end)
	it("closes child scopes and survives a failing task", function()
		local log = {}
		local s = Scope.new()
		local child = s:child()
		child:add(function() table.insert(log, "child") end)
		s:add(function() error("oops", 0) end)
		s:add(function() table.insert(log, "last added") end)
		local errors = s:close()
		expect(log).toEqual({ "last added", "child" })
		expect(errors).toEqual({ "oops" })
		expect(child:isClosed()).toBe(true)
	end)
	it("cleans immediately when adding to a closed scope", function()
		local s = Scope.new()
		s:close()
		local ran = false
		s:add(function() ran = true end)
		expect(ran).toBe(true)
	end)
end)
Spec.run()
```

All nine tests in that file pass, including three for the `Scope` module from Section 2.7.

#### Walkthrough: wiring the loader into a real server

1. In `ServerScriptService/Server`, create a ModuleScript per service, each returning a service table.
2. Create one Script, `ServerMain`, that requires every service module, passes them to `Loader.boot`, and logs the report.
3. Mark the game as unhealthy if a critical service failed, so the matchmaker stops sending players here (Chapter 10).

```luau
--!strict
-- ServerScriptService/Server/ServerMain (Studio)
local ServerScriptService = game:GetService("ServerScriptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Loader = require(ReplicatedStorage.Shared.Util.Loader)

local services = {}
for _, module in ServerScriptService.Server.Services:GetDescendants() do
	if module:IsA("ModuleScript") and module.Name:match("Service$") then
		table.insert(services, require(module) :: any)
	end
end

local report = Loader.boot(services)
print("services started: " .. table.concat(report.order, ", "))

local CRITICAL = { ProfileService = true, RiftService = true }
for name, reason in report.failed do
	warn(`service {name}: {reason}`)
	if CRITICAL[name] then
		workspace:SetAttribute("ServerHealthy", false)
	end
end
```

A service module looks like this. Note that it never requires another service directly; it receives them through `deps`:

```luau
--!strict
-- ServerScriptService/Server/Services/Inventory/InventoryService (Studio)
local InventoryService = {
	name = "InventoryService",
	dependencies = { "ProfileService", "TelemetryService" },
}

local profiles: any
local analytics: any

function InventoryService:init(deps)
	profiles = deps.ProfileService
	analytics = deps.TelemetryService
end

function InventoryService:start()
	-- May yield. Every service has finished init by now.
end

function InventoryService:grant(player: Player, defId: string, count: number)
	local profile = profiles:get(player)
	-- ...add the item, then:
	analytics:logItemSource(player, defId, count)
end

return InventoryService
```

### 2.5 Dependency injection, the plain way

"Dependency injection" sounds grander than it is: a module receives the things it uses instead of fetching them itself. The loader injects services. The same idea, applied to engine APIs, is what makes services testable.

`ProfileService` needs a data store. Instead of calling `DataStoreService:GetDataStore` inside, it receives an object with the four methods it uses. In the live game that object is a thin adapter over the real API; in tests it is an in-memory fake (Chapter 9 builds one with real `UpdateAsync` semantics):

```luau
--!strict
-- ServerScriptService/Server/Adapters/DataStoreAdapter (Studio)
local DataStoreService = game:GetService("DataStoreService")

export type Store = {
	getAsync: (self: Store, key: string) -> any,
	updateAsync: (self: Store, key: string, fn: (any, any) -> (any, { number }?, any)) -> any,
	removeAsync: (self: Store, key: string) -> any,
}

local Adapter = {}

function Adapter.new(name: string): Store
	local store = DataStoreService:GetDataStore(name)
	local options = Instance.new("DataStoreGetOptions")
	options.UseCache = false
	local self = {}
	function self:getAsync(key: string)
		return store:GetAsync(key, options)
	end
	function self:updateAsync(key: string, fn)
		return store:UpdateAsync(key, fn)
	end
	function self:removeAsync(key: string)
		return store:RemoveAsync(key)
	end
	return self :: any
end

return Adapter
```

Three things are worth noticing. The adapter's interface is the small subset the game uses, not the whole API, so a fake is short. The adapter fixes one policy in one place: reads bypass the four-second `GetAsync` cache, which matters for session locks (Chapter 9). And the adapter is where request counting and budgets will go (Chapter 11), because every data store call now passes through it.

Do the same for time. Code that calls `os.time()` or `workspace:GetServerTimeNow()` directly cannot be tested at "two days later". A `Clock` with a `now()` method can be replaced by a fake clock that tests move forward by hand.

### 2.6 Events inside the server

Services talk to each other in two ways. **Direct calls** (`inventory:grant(...)`) are right when the caller needs the result, or when it matters that something happens now. **Events** are right when the caller should not know who is listening: when a run ends, the rift service announces it, and analytics, quests, achievements and the matchmaker react without the rift service knowing they exist.

The trap is using events for everything. An event bus with fifty event names and no types is a set of global variables with extra steps: nobody knows who fires what. Keep events few, typed and owned. Each event is declared by the service that fires it, as a typed `Signal` field (the `Signal` module from Chapter 6 of the first book):

```luau
--!strict
-- Inside RiftService (Studio)
local Signal = require(game:GetService("ReplicatedStorage").Shared.Util.Signal)

export type RunEnded = { runId: string, reason: "collapsed" | "allExtracted", extractedUserIds: { number } }

local RiftService = {
	name = "RiftService",
	dependencies = {},
	runEnded = Signal.new() :: Signal.Signal<RunEnded>,
}
```

A listener declares the dependency honestly, because it really does depend on the rift service existing:

```luau
-- Inside QuestService (Studio)
local QuestService = { name = "QuestService", dependencies = { "RiftService" } }

function QuestService:init(deps)
	deps.RiftService.runEnded:Connect(function(event)
		for _, userId in event.extractedUserIds do
			-- advance "extract 3 times" quests for userId
		end
	end)
end
```

### 2.7 Lifetimes and cleanup with scopes

Most leaks in Roblox games come from things that should die with a player, a round or a UI screen and do not: connections, spawned threads, cloned instances, tweens. The fix is to make lifetime an object. A `Scope` collects cleanup work as it is created and runs it all, newest first, when the lifetime ends:

```luau
--!strict
-- Scope: collects cleanup work and runs it once, newest first.
-- Accepts functions, objects with Destroy or Disconnect, and child scopes.
-- Runs in any Luau.

local Scope = {}
Scope.__index = Scope

type ScopeFields = { _tasks: { any }, _closed: boolean, _errors: { string } }
export type Scope = setmetatable<ScopeFields, typeof(Scope)>

function Scope.new(): Scope
	return setmetatable({ _tasks = {}, _closed = false, _errors = {} }, Scope)
end

-- Adds a task and returns it, so you can write: local conn = scope:add(signal:Connect(f))
function Scope.add<T>(self: Scope, item: T): T
	if self._closed then
		-- Adding to a closed scope cleans the item up at once, so nothing leaks.
		Scope._clean(self, item)
		return item
	end
	table.insert(self._tasks, item)
	return item
end

function Scope.child(self: Scope): Scope
	return self:add(Scope.new())
end

function Scope._clean(self: Scope, item: any)
	local ok, err = pcall(function()
		local kind = typeof(item)
		if kind == "function" then
			item()
		elseif kind == "table" and getmetatable(item) == Scope then
			item:close()
		elseif kind == "RBXScriptConnection" or (kind == "table" and type(item.Disconnect) == "function") then
			item:Disconnect()
		elseif kind == "Instance" or (kind == "table" and type(item.Destroy) == "function") then
			item:Destroy()
		else
			error("cannot clean up a " .. kind)
		end
	end)
	if not ok then
		table.insert(self._errors, tostring(err))
	end
end

-- Runs every task, newest first. One failing task does not stop the others.
-- Returns the list of error messages (empty if all succeeded).
function Scope.close(self: Scope): { string }
	if self._closed then
		return self._errors
	end
	self._closed = true
	for i = #self._tasks, 1, -1 do
		local item = self._tasks[i]
		self._tasks[i] = nil
		Scope._clean(self, item)
	end
	return self._errors
end

function Scope.isClosed(self: Scope): boolean
	return self._closed
end

return Scope
```

Design choices, each driven by a real bug:

- **Newest first.** Things created later often depend on things created earlier (a connection on an instance), so they are cleaned up first.
- **Failures are collected, not thrown.** If one cleanup function errors, the rest still run. A half-cleaned scope is the worst outcome.
- **Adding to a closed scope cleans immediately.** A player can leave while their data is still loading. When the load finishes and the code adds its connections to the player's scope, they are cleaned up on the spot instead of leaking.
- **Child scopes.** A run has a scope; each squad in it has a child scope; closing the run closes every squad.

Every service that holds per-player state creates a scope when the player joins and closes it when they leave:

```luau
--!strict
-- Pattern used by per-player services (Studio)
local Players = game:GetService("Players")
local Scope = require(game:GetService("ReplicatedStorage").Shared.Util.Scope)

local playerScopes: { [Player]: Scope.Scope } = {}

local function onPlayerAdded(player: Player)
	local scope = Scope.new()
	playerScopes[player] = scope
	scope:add(player:GetAttributeChangedSignal("SquadId"):Connect(function()
		-- react to squad changes
	end))
	scope:add(function()
		playerScopes[player] = nil
	end)
end

Players.PlayerAdded:Connect(onPlayerAdded)
Players.PlayerRemoving:Connect(function(player)
	local scope = playerScopes[player]
	if scope then
		scope:close()
	end
end)
```

### 2.8 Data definitions are code, and code is tested

Rift Raiders has about 400 item definitions, 30 drone types and 12 zone themes. They live in ModuleScripts under `Shared/Data` as plain tables, not in Studio instances, for three reasons: they diff cleanly in Git, they load on the client and the server identically, and they can be validated by tests.

```luau
--!strict
-- ReplicatedStorage/Shared/Data/Items (Runs in any Luau)
export type ItemDef = {
	id: string,
	kind: "weapon" | "armor" | "gadget" | "material" | "cosmetic",
	rarity: "common" | "rare" | "epic" | "legendary",
	stack: number, -- 1 for unique items
	sellPrice: number,
	tradeable: boolean,
}

local Items: { [string]: ItemDef } = {
	scrap_metal = { id = "scrap_metal", kind = "material", rarity = "common", stack = 500, sellPrice = 2, tradeable = true },
	pulse_rifle = { id = "pulse_rifle", kind = "weapon", rarity = "rare", stack = 1, sellPrice = 150, tradeable = true },
	founders_cape = { id = "founders_cape", kind = "cosmetic", rarity = "epic", stack = 1, sellPrice = 0, tradeable = false },
}

return table.freeze(Items)
```

A data test (Chapter 4) checks every definition: the `id` matches its key, `stack` is a positive integer, `sellPrice` is not more than the item's crafting cost (or players can craft and sell for profit forever), and every item named in a loot table exists. Catching a typo in a loot table in CI is far cheaper than discovering that a legendary drop has been `nil` for a week.

### 2.9 Constants, configuration and live config

Values that tune the game sit on a spectrum:

| Kind | Changes | Lives in | Example |
| --- | --- | --- | --- |
| Constants | Never without a code change | A module next to the code that uses it | Maximum squad size |
| Data | With a release | `Shared/Data` modules | Item stats |
| Live config | Any time, without a release | `ConfigService` (Chapter 15) | Event drop-rate multiplier |

The mistake is putting everything in live config "for flexibility". Every live value is a value that can be changed by mistake at 3 a.m., is not covered by your tests and is not in Git history. Use live config for what genuinely needs to change without a release: events, prices under test, kill switches. Keep the rest in code.

### 2.10 Rules the team agrees on

Architecture lives in habits, not diagrams. Rift Raiders' team keeps a short list in the repository's `CONTRIBUTING.md`, and code review checks it:

1. Shared modules never reference `game`, `workspace` or any service.
2. Services name their dependencies; no service `require`s another service.
3. Engine data APIs (`DataStoreService`, `MemoryStoreService`, `MessagingService`, `HttpService`) are called only from adapters.
4. Every per-player or per-run resource is added to a scope.
5. Every remote handler validates with `Check` before doing anything else (Chapter 7).
6. New modules are `--!strict` and have tests if they are in the shared core.
7. A decision that changes one of these rules gets a short written record in `docs/decisions/` saying what was decided and why.

Rule 7 matters more than it looks. Six months from now, someone will ask why trades go through a ledger instead of a direct swap (Chapter 9). The answer should be a file, not a memory.

### 2.11 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Yielding in `init` | Every later service waits; one slow DataStore call delays the whole boot | Do slow work in `start` |
| Requiring services directly | Hidden cycles and start-up order | Declare dependencies; let the loader inject them |
| Shared modules that touch the engine | Cannot be tested outside Studio or run in parallel | Pass data in, return decisions out |
| One giant `RemoteEvent` handler module | Every feature conflicts in one file | Remotes belong to the service that owns the feature |
| Forgetting `PlayerRemoving` cleanup | Memory and connections grow forever | One scope per player, closed on leave |
| Everything in live config | Untested, unreviewed values change in production | Live config only for what must change without a release |
| Catch-all `GameService` | Merge conflicts, no clear owner | Split by domain; one owner per service |

### Exercises

1. **Optional dependencies.** Extend `Loader` so a service can list `optionalDependencies`. They are injected if present and healthy, and `nil` otherwise, and they never cause a skip. Write a test where `QuestService` optionally depends on a failing `TelemetryService` and still starts.
2. **Boot timing.** Add timing to `Loader.boot` so the report includes how long each `init` took, using an injected `clock` function. Write a test with a fake clock that advances 5 ms per call.
3. **Find the cycle.** A teammate's services are `Shop -> Wallet`, `Wallet -> Ledger`, `Ledger -> Audit`, `Audit -> Shop`, `Quest -> Shop`. Without running code, write the message `Loader.sort` reports, then explain how you would break the cycle using an event (Section 2.6).
4. **Scope timeouts.** Add `Scope:delay(seconds, fn)` that schedules `fn` with an injected scheduler and cancels it if the scope closes first. Test both orders: close before the delay fires, and fire before close.
5. **Data validation.** Write a test that loads a list of item definitions and a list of loot table entries and reports every loot entry naming an unknown item, and every item whose `id` does not match its key. Use it on a small sample with two deliberate mistakes.

## Chapter 3: The professional toolchain: Rojo, Wally, Git and CI

Studio is a fine editor for one person. For a team it has three weaknesses: the code lives inside a place file that Git cannot diff, every tool you might want (a linter, a formatter, a type checker in CI) has to run inside Studio, and two people editing the same script at once overwrite each other. The professional answer is to keep code as files on disk, sync them into Studio with Rojo, manage packages with Wally, check every change automatically, and publish from a pipeline rather than from someone's laptop.

Chapter 19 of the first book introduced Rojo in outline. This chapter sets up Rift Raiders' whole toolchain, step by step, and explains each choice.

### 3.1 The pieces and what each one does

| Tool | Job | Config file |
| --- | --- | --- |
| Rokit | Installs pinned versions of every other tool, per project | `rokit.toml` |
| Rojo | Syncs files on disk into Studio, and builds place files | `default.project.json` |
| Wally | Installs Luau packages from a registry | `wally.toml` |
| StyLua | Formats Luau code | `stylua.toml` |
| Selene | Lints Luau for common bugs | `selene.toml` |
| luau-lsp | Type checking and autocomplete in VS Code, and `luau-lsp analyze` in CI | `.luaurc` |
| Lune | Runs Luau scripts outside Roblox: build steps, data checks, tests | none |
| Git and GitHub | History, review and CI | `.github/workflows/*.yml` |

None of these are made by Roblox, though Roblox's own documentation recommends Rojo and Rokit and its own example `rokit.toml` pins Rojo, Wally and Lune. All are open source and widely used.

### 3.2 Pinning tools with Rokit

Every developer, and every CI machine, must run the same tool versions, or the formatter on one laptop rewrites what another laptop formatted. Rokit reads a `rokit.toml` at the project root and installs exactly those versions:

```toml
[tools]
rojo = "rojo-rbx/rojo@7.7.1"
wally = "upliftgames/wally@0.3.2"
lune = "lune-org/lune@0.10.4"
# stylua, selene and luau-lsp are added the same way with rokit add
```

Walkthrough, once per machine and once per project:

1. Install Rokit with the script from its GitHub page (or `cargo install rokit --locked`, then `rokit self-install`).
2. In a new project folder, run `rokit init` to create an empty `rokit.toml`.
3. Add each tool with `rokit add`, for example `rokit add rojo-rbx/rojo`. Rokit writes the latest version into the file. Commit the file.
4. On any other machine, `rokit install` installs every pinned tool.

The three versions above are the ones in Roblox's own Rojo documentation in December 2026. Pin whatever is current when you start, and upgrade deliberately, one tool per pull request, so a broken upgrade is easy to find and revert.

### 3.3 The Rojo project file

Rojo maps folders on disk to places in the Roblox data model. Rift Raiders' `default.project.json`:

```json
{
	"name": "RiftRaiders",
	"tree": {
		"$className": "DataModel",
		"ReplicatedStorage": {
			"Shared": { "$path": "src/shared" },
			"Packages": { "$path": "Packages" }
		},
		"ServerScriptService": {
			"Server": { "$path": "src/server" }
		},
		"ServerStorage": {
			"ServerPackages": { "$path": "ServerPackages" },
			"Tests": { "$path": "tests" }
		},
		"StarterPlayer": {
			"StarterPlayerScripts": {
				"Client": { "$path": "src/client" }
			}
		},
		"Workspace": {
			"$properties": {
				"StreamingEnabled": true,
				"SignalBehavior": "Deferred"
			}
		}
	}
}
```

How files become instances:

| On disk | In Studio |
| --- | --- |
| `Foo.luau` | ModuleScript named `Foo` |
| `Foo.server.luau` | Script named `Foo` (server) |
| `Foo.client.luau` | LocalScript named `Foo` |
| A folder | Folder |
| A folder with `init.luau` | ModuleScript whose children are the folder's other files |
| `Foo.model.json` | An instance described in JSON |
| `Foo.rbxm` / `Foo.rbxmx` | A model file, for assets built in Studio |
| `Foo.meta.json` | Extra properties for `Foo` |

A note on folders with `init.luau`: Roblox's require-by-string treats a ModuleScript's children as reachable with `@self/`, and recent engine versions reject implicit `Init` modules. If a folder needs to be a module, make it one explicitly with `init.luau` and require its children with `require("@self/Child")`.

What stays in Studio: maps, models, terrain, lighting and UI layouts built visually. Rojo can sync those too, as `.rbxm` files, but artists usually keep working in a place file, and programmers sync code into it. Rift Raiders keeps the map in a place file under version control as a binary `.rbxl` (Git stores it; it just cannot diff it), and keeps all code on disk.

### 3.4 Daily work with `rojo serve`

1. Install the Studio plugin once with `rojo plugin install`.
2. In a terminal at the project root, run `rojo serve`. It watches the files.
3. In Studio, open the Rojo plugin and click **Connect**. The code tree in Studio now mirrors the disk.
4. Edit code in VS Code (or any editor). Each save appears in Studio within a moment. Rojo 7.7 sends changes over a WebSocket, so sync is fast even on large projects.
5. Press Play in Studio to test as usual.

Two rules keep sync safe. **Edit code only on disk.** A change made to a synced script inside Studio is overwritten by the next sync from disk. And **do not sync into a live Team Create session that others are editing**; use a personal copy of the place for development.

For a project that started in Studio, Rojo 7.7 added `rojo syncback`, which turns an existing place file into a project on disk according to `syncbackRules` in the project file. Run it once, review the result, commit it, and from then on work from disk.

### 3.5 Packages with Wally

Wally installs Luau packages (libraries other people publish) into a `Packages` folder. Rift Raiders' `wally.toml`:

```toml
[package]
name = "riftraiders/game"
version = "0.1.0"
registry = "https://github.com/UpliftGames/wally-index"
realm = "shared"

[dependencies]
Promise = "evaera/promise@4.0.0"

[server-dependencies]
# server-only packages, such as a data library, go here

[dev-dependencies]
Jest = "jsdotlua/jest@3.10.0"
JestGlobals = "jsdotlua/jest-globals@3.10.0"
```

- `dependencies` go to `Packages` (replicated, usable on both sides).
- `server-dependencies` go to `ServerPackages`, mapped into `ServerStorage` so clients never receive them.
- `dev-dependencies` go to `DevPackages`, used only by tests and never mapped into the shipped game.

Run `wally install` after changing the file. The `Packages` folders are generated: add them to `.gitignore` and commit `wally.lock`, which pins exact versions so everyone gets the same code.

Treat every dependency as code you now own. Before adding one, read its source, check how recently it was maintained and how many projects use it, and prefer small libraries that do one thing. A package can do anything your game can do, including read player data and call remotes. The versions above are examples; check the registry for current ones.

### 3.6 Formatting and linting

A formatter ends arguments about style, and makes diffs show only real changes. Rift Raiders' `stylua.toml`:

```toml
column_width = 120
line_endings = "Unix"
indent_type = "Tabs"
indent_width = 4
quote_style = "AutoPreferDouble"
call_parentheses = "Always"
```

Run `stylua src tests` to format, and `stylua --check src tests` in CI to fail on unformatted code.

Selene catches bugs the type checker does not care about: unused variables, shadowed locals, `if` branches that are identical, comparisons with `NaN`, and deprecated Roblox APIs. Its `selene.toml`:

```toml
std = "roblox"

[lints]
shadowing = "warn"
unused_variable = "warn"
deprecated = "warn"
```

With `std = "roblox"`, Selene generates a description of Roblox's globals on first run and refreshes it every few hours, so it knows `game`, `workspace` and the services. Run `selene src` locally and in CI.

### 3.7 Types in your editor and in CI

The `luau-lsp` extension for VS Code gives you the same type checking and autocomplete as Studio's script editor, plus types for your Rojo tree:

1. Install the **Luau Language Server** extension in VS Code.
2. Generate a sourcemap so it knows where each file sits in the data model: `rojo sourcemap default.project.json --output sourcemap.json`. With `rojo sourcemap --watch`, it updates as you add files. Add `sourcemap.json` to `.gitignore`.
3. The extension reads `.luaurc` (Chapter 1) for strictness and lint settings.

For CI, the same tool has a command-line mode, `luau-lsp analyze`, which type-checks files without an editor. It needs the sourcemap and a file of Roblox type definitions; the luau-lsp project publishes the definitions file it uses. A typical invocation:

```bash
rojo sourcemap default.project.json --output sourcemap.json
luau-lsp analyze --sourcemap=sourcemap.json --definitions=globalTypes.d.luau --base-luaurc=.luaurc src
```

Flags change between versions, so check `luau-lsp analyze --help` for yours. The point is the habit: a pull request whose types do not check does not merge.

### 3.8 Git for a Roblox team

*Git, the Command Line and Developer Tools* in this library teaches Git itself. What is specific to Roblox teams:

- **`.gitignore`**: `Packages/`, `ServerPackages/`, `DevPackages/`, `sourcemap.json`, `*.rbxl.lock`, `*.rbxlx.lock` and any build output.
- **Binary place files**: Git LFS (Large File Storage) keeps large `.rbxl` files out of the main history. Enable it for `*.rbxl` and `*.rbxm` before the first commit of one.
- **Branch per change, small pull requests.** A pull request that touches one service and its tests is reviewed in minutes; one that touches twenty files waits for days and conflicts with everything.
- **Protect `main`.** In the repository settings, require a passing CI run and one approving review before merging. Nobody pushes to `main` directly, including leads.
- **Map edits are serialised.** Two people cannot merge edits to the same binary place file. Agree who holds the map file at a time, or split the map into several `.rbxm` models that different people own.

### 3.9 Continuous integration with GitHub Actions

Continuous integration (CI) runs the same checks on every pull request, on a clean machine, so "it works on my machine" stops being an argument. Rift Raiders' workflow, in `.github/workflows/ci.yml`:

```yaml
name: CI
on:
  pull_request:
  push:
    branches: [main]

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Install Rokit
        run: |
          curl -sSf https://raw.githubusercontent.com/rojo-rbx/rokit/main/scripts/install.sh | bash
          echo "$HOME/.rokit/bin" >> "$GITHUB_PATH"
      - name: Install tools
        run: rokit install
      - name: Install packages
        run: wally install
      - name: Format
        run: stylua --check src tests
      - name: Lint
        run: selene src
      - name: Types
        run: |
          rojo sourcemap default.project.json --output sourcemap.json
          luau-lsp analyze --sourcemap=sourcemap.json --definitions=globalTypes.d.luau --base-luaurc=.luaurc src
      - name: Unit tests
        run: lune run scripts/run-tests
      - name: Build place
        run: rojo build default.project.json --output RiftRaiders.rbxl
      - uses: actions/upload-artifact@v4
        with:
          name: place
          path: RiftRaiders.rbxl
```

The steps run cheapest first, so a formatting mistake fails in seconds, not after the build. The unit tests run with Lune, which executes Luau outside Roblox; they cover the shared core, which by the rule in Chapter 2 never touches the engine. Engine-dependent tests run inside Roblox instead, through Open Cloud (Chapter 4).

The `globalTypes.d.luau` file is committed to the repository (downloaded from the luau-lsp project when you upgrade luau-lsp), so CI does not depend on a download at run time. Rokit asks a person to trust each tool the first time it installs it; on a CI machine nobody can answer, so check Rokit's documentation for the non-interactive option in your version and add it to the install step.

### 3.10 Publishing from a pipeline

Publishing by pressing **File > Publish** in Studio has two problems: it publishes whatever is in that person's Studio, which may include unsynced experiments, and it leaves no record of which commit is live. Rift Raiders publishes from CI instead, using the Open Cloud place publishing API.

Set up once:

1. On the Creator Dashboard, create an Open Cloud API key **under your user account** (group-owned keys cannot be given the publish permission). Give it the `universe-places:write` permission for the game, which allows saving, and `universe:publish`, which allows publishing.
2. Restrict the key to the CI provider's IP ranges if you can, and set an expiry.
3. Store the key as a GitHub Actions secret named `ROBLOX_API_KEY`. Never commit it.

The publish step uploads the built place file:

```bash
curl --fail --location --request PATCH \
  "https://apis.roblox.com/assets/v1/assets/${PLACE_ID}" \
  --header "x-api-key: ${ROBLOX_API_KEY}" \
  --form 'request={"assetId": '"${PLACE_ID}"', "assetType": "Place", "published": true}' \
  --form "fileContent=@RiftRaiders.rbxl;type=application/octet-stream"
```

The response contains an operation path. The upload finishes asynchronously; poll `GET https://apis.roblox.com/assets/v1/operations/{operationId}` with the same key until `done` is `true`, then check for an error in the result. With `"published": false`, the same call saves a new version without making it live, which is how Rift Raiders deploys to its test place first.

Rift Raiders' release flow:

1. Merging to `main` builds and saves a version to the **test place** (a separate place in a separate test experience, with its own DataStores).
2. QA plays the test place. Automated smoke tests run there too (Chapter 4).
3. A person creates a Git tag such as `v1.14.0`. The tag triggers a workflow that publishes the same built file to the live place.
4. The workflow writes the commit hash and version into the place before building (a generated `Shared/Version.luau`), so the live game can log which code it is running.

Step 3 is a person on purpose. Publishing is the moment real players get new code. A tag is a deliberate, reviewable act, and the build it publishes is byte-for-byte the one QA tested.

### 3.11 Collaboration settings in Studio

When code lives on disk, Studio's own collaboration features matter less, but two still apply:

- **Team Create** is still how artists and level designers share the place file. Programmers connect Rojo to their own copy, not to the shared Team Create place.
- **Drafts and collaborative editing** for scripts should be off in places where Rojo owns the code, so there is exactly one source of truth.

### 3.12 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Editing synced scripts in Studio | The next sync silently overwrites the change | Edit on disk only |
| Unpinned tool versions | Formatter or linter disagrees between machines and CI | Rokit with exact versions |
| Committing `Packages/` | Huge diffs, merge conflicts in vendored code | Ignore it; commit `wally.lock` |
| Dev packages mapped into the game | Test frameworks ship to every client | `dev-dependencies` go to `DevPackages`, never mapped into the shipped tree |
| API key in the repository | Anyone with read access can publish your game | CI secret, IP restriction, expiry |
| Publishing from Studio | Unknown code goes live; nothing ties it to a commit | Publish from CI on a tag; stamp the version |
| One huge pull request per feature | Slow reviews, constant conflicts | Small pull requests per service |

### Exercises

1. **Project file.** Write the `default.project.json` entries that map `src/shared/Net` into `ReplicatedStorage/Shared/Net` and put a `Remotes.model.json` defining a Folder with two RemoteEvents (`Fire`, `Reload`) and one UnreliableRemoteEvent (`Aim`) inside it.
2. **Version stamping.** Write a Lune script (or plain shell) that writes `src/shared/Version.luau` returning `{ commit = "<hash>", builtAt = <unix time> }` from environment variables, and a Luau test that checks the file returns a table with a 40-character hexadecimal commit.
3. **CI order.** The CI job above takes 40 seconds to format-check, 2 minutes to install packages, 30 seconds to lint and 3 minutes to type-check. A teammate proposes running type-checking first "because it catches the most". Argue for or against in four sentences.
4. **Two places, two data stores.** Explain how a separate test experience protects live player data, and name two things that must differ between the test and live builds (hint: one is in `Version.luau`, one is an ID).
5. **Poll the publish operation.** Write a shell function that takes the operation path from the publish response and polls it every 5 seconds, up to 2 minutes, failing the job if it reports an error or never finishes. Use `curl` and `jq`.

## Chapter 4: Testing Luau code

Tests are what let a team change a large game without fear. Without them, every refactor of the trade system is a gamble with players' items, and every fix risks breaking something three systems away that nobody thinks to try in Studio. Chapter 19 of the first book wrote a handful of tests for Shard Rush's rules. This chapter builds the testing practice Rift Raiders runs on: a test framework small enough to read in five minutes, fakes for the engine, property-based tests that search for bugs you did not think of, and a way to run engine tests inside real Roblox servers from CI.

### 4.1 What to test, and how much

Not all code deserves the same testing. A useful map:

| Code | How to test | Where it runs | How much |
| --- | --- | --- | --- |
| Shared core: rules, validators, economy, encoders | Unit tests and property tests | Any Luau, in CI on every pull request | Nearly all of it |
| Services, with engine access behind adapters | Unit tests with fakes for the adapters | Any Luau, in CI | The decision logic; not the wiring |
| Adapters | A few integration tests against the real API | Inside Roblox, on the test experience | Happy path and one failure each |
| Whole game | Smoke tests and playtests | Test place, before release | The critical paths: join, play a run, extract, trade, buy |

The shape matters more than the numbers: many fast tests at the bottom, a few slow ones at the top. A test that runs in a millisecond gets run hundreds of times a day. A test that needs a live server runs before a release, if someone remembers.

Rift Raiders' rule from Chapter 2, that the shared core never touches the engine, is what makes this possible. Code that decides is pure and tested exhaustively; code that acts on the engine is thin and tested lightly.

### 4.2 A test framework you can read

Large frameworks such as Jest-Lua (Section 4.8) are excellent inside Roblox. For the shared core, Rift Raiders uses a framework of about 150 lines, `Spec`, that runs anywhere Luau runs, has no dependencies, and is short enough that nobody has to guess what it does:

```luau
--!strict
-- Spec: a small test framework with describe, it and expect.
-- Runs in any Luau. Used by every test in this book.

local Spec = {}

type TestCase = { name: string, fn: () -> () }
type Group = { name: string, tests: { TestCase }, before: (() -> ())? }

local groups: { Group } = {}
local current: Group? = nil

local function deepEqual(a: any, b: any, seen: { [any]: any }?): boolean
	if a == b then
		return true
	end
	if type(a) ~= "table" or type(b) ~= "table" then
		return false
	end
	local visited = seen or {}
	if visited[a] == b then
		return true
	end
	visited[a] = b
	for k, v in a do
		if not deepEqual(v, b[k], visited) then
			return false
		end
	end
	for k in b do
		if a[k] == nil then
			return false
		end
	end
	return true
end
Spec.deepEqual = deepEqual

local function show(v: any): string
	if type(v) == "string" then
		return string.format("%q", v)
	elseif type(v) == "table" then
		local parts = {}
		for k, x in v do
			table.insert(parts, tostring(k) .. "=" .. show(x))
			if #parts > 8 then
				table.insert(parts, "...")
				break
			end
		end
		return "{" .. table.concat(parts, ", ") .. "}"
	end
	return tostring(v)
end

function Spec.describe(name: string, body: () -> ())
	local group: Group = { name = name, tests = {} }
	table.insert(groups, group)
	current = group
	body()
	current = nil
end

function Spec.beforeEach(fn: () -> ())
	assert(current, "beforeEach must be inside describe")
	current.before = fn
end

function Spec.it(name: string, fn: () -> ())
	assert(current, "it must be inside describe")
	table.insert(current.tests, { name = name, fn = fn })
end

function Spec.expect(actual: any)
	local m = {}
	local function fail(msg: string)
		error(msg, 3)
	end
	function m.toBe(expected: any)
		if actual ~= expected then
			fail("expected " .. show(expected) .. ", got " .. show(actual))
		end
	end
	function m.toEqual(expected: any)
		if not deepEqual(actual, expected) then
			fail("expected " .. show(expected) .. ", got " .. show(actual))
		end
	end
	function m.toBeNear(expected: number, tolerance: number?)
		local tol = tolerance or 1e-6
		if type(actual) ~= "number" or math.abs(actual - expected) > tol then
			fail("expected " .. tostring(expected) .. " +/- " .. tostring(tol) .. ", got " .. show(actual))
		end
	end
	function m.toBeNil()
		if actual ~= nil then
			fail("expected nil, got " .. show(actual))
		end
	end
	function m.toBeTruthy()
		if not actual then
			fail("expected a truthy value, got " .. show(actual))
		end
	end
	function m.toBeFalsy()
		if actual then
			fail("expected a falsy value, got " .. show(actual))
		end
	end
	function m.toBeGreaterThan(n: number)
		if not (actual > n) then
			fail("expected more than " .. tostring(n) .. ", got " .. show(actual))
		end
	end
	function m.toBeLessThan(n: number)
		if not (actual < n) then
			fail("expected less than " .. tostring(n) .. ", got " .. show(actual))
		end
	end
	function m.toThrow(pattern: string?)
		local ok, err = pcall(actual)
		if ok then
			fail("expected an error, but none was raised")
		elseif pattern and not string.find(tostring(err), pattern, 1, true) then
			fail("expected an error containing " .. show(pattern) .. ", got " .. show(err))
		end
	end
	return m
end

-- Runs every registered test. Returns passed and failed counts.
function Spec.run(quiet: boolean?): (number, number)
	local passed, failed = 0, 0
	for _, group in groups do
		for _, test in group.tests do
			if group.before then
				group.before()
			end
			local ok, err = pcall(test.fn)
			if ok then
				passed += 1
				if not quiet then
					print("  ok   " .. group.name .. " > " .. test.name)
				end
			else
				failed += 1
				print("  FAIL " .. group.name .. " > " .. test.name .. ": " .. tostring(err))
			end
		end
	end
	table.clear(groups)
	print(string.format("%d passed, %d failed", passed, failed))
	return passed, failed
end

return Spec
```

How it fits together:

1. `describe` creates a group and runs its body immediately. Inside the body, each `it` records a test case without running it.
2. `Spec.run` runs every recorded test inside `pcall`. A failing `expect` raises an error with level 3, so the message points at the test line, not at the framework.
3. `toEqual` compares deeply, handling cycles by remembering which pairs of tables it has already matched. `toBe` compares with `==`, so two equal-looking tables are not `toBe` each other: use `toEqual` for contents and `toBe` for identity.
4. `beforeEach` runs before every test in its group, so each test starts from fresh state.
5. The run returns pass and fail counts, which a CI runner turns into an exit code.

Every test file in this book follows the same pattern:

```luau
--!strict
-- tests/Example.spec.luau (Runs in any Luau)
local Spec = require("./Spec")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

describe("Damage", function()
	it("halves damage through full armor", function()
		expect(0.5 * 40).toBe(20)
	end)
end)

Spec.run()
```

### 4.3 Writing good unit tests

A good test is fast, deterministic and readable, and fails for one reason. Habits that get there:

- **One behaviour per test, named as a sentence.** "rejects a trade when the partner left" tells you what broke when it fails. "test trade 3" does not.
- **Arrange, act, assert.** Build the inputs, call the function once, check the result. If a test needs two acts, it is two tests.
- **Test behaviour, not implementation.** Check what `TradeRules.validate` returns, not which helper it called. Tests tied to internals break on every refactor and teach the team to delete tests.
- **No randomness, no real time.** Seeded random generators and fake clocks only. A test that fails one run in fifty is worse than no test, because it teaches people to ignore red builds.
- **Test the edges.** Zero, one, the maximum, one past the maximum, negative, `NaN`, empty tables, duplicate entries. Most bugs live at edges.

### 4.4 Fakes for the engine

A fake is a working, simplified implementation of something your code depends on. Rift Raiders fakes three things:

- **A fake clock**: `now()` returns a number the test controls, and `advance(seconds)` moves it. With it, a test can check that a daily reward resets at midnight without waiting a day.
- **A fake data store** with real `UpdateAsync` semantics, including the ability to make the next call fail, so tests can prove the session lock survives errors. Chapter 9 builds it.
- **A fake memory store** sorted map and queue, for the matchmaker (Chapter 10).

Prefer fakes to mocks. A mock records which calls were made and checks them against expectations ("`SetAsync` was called once with these arguments"). That couples the test to the implementation: switch from `SetAsync` to `UpdateAsync`, which is a fix, and the mock test fails. A fake just behaves like the real thing, so the test checks outcomes ("after the save, the stored profile has 300 coins") and survives refactors.

A fake clock is short enough to show whole:

```luau
--!strict
-- FakeClock (Runs in any Luau)
local FakeClock = {}

function FakeClock.new(start: number?)
	local t = start or 0
	local clock = {}
	function clock.now(): number
		return t
	end
	function clock.advance(seconds: number)
		t += seconds
	end
	return clock
end

return FakeClock
```

### 4.5 Property-based testing

Unit tests check the cases you thought of. Property-based tests check cases you did not. Instead of writing inputs, you write a **property**, something that must be true for every valid input, and a **generator** that makes random valid inputs. The framework runs the property on hundreds of generated inputs. When one fails, it **shrinks** the input, trying smaller versions until it finds the smallest one that still fails, and reports that.

First, a seeded random generator. Roblox's `Random` is fine for gameplay, but Roblox does not promise its sequence stays the same across engine updates, and it does not exist outside Roblox. Tests and procedural generation (Chapter 14) need the same numbers from the same seed forever, on every machine, so Rift Raiders implements a small, well-known generator, mulberry32:

```luau
--!strict
-- Rng: a small, fast, seedable random generator (mulberry32).
-- Same seed, same sequence, on every machine and every Luau version,
-- which Roblox's Random does not promise across engine updates.
-- Runs in any Luau.

local Rng = {}
Rng.__index = Rng

type RngFields = { _state: number }
export type Rng = setmetatable<RngFields, typeof(Rng)>

-- 32-bit multiply that wraps like C's uint32 multiply.
local function imul(a: number, b: number): number
	local aLo, aHi = bit32.band(a, 0xFFFF), bit32.rshift(a, 16)
	local bLo, bHi = bit32.band(b, 0xFFFF), bit32.rshift(b, 16)
	local cross = bit32.band(aHi * bLo + aLo * bHi, 0xFFFF)
	return bit32.band(aLo * bLo + bit32.lshift(cross, 16), 0xFFFFFFFF)
end
Rng.imul = imul

function Rng.new(seed: number): Rng
	return setmetatable({ _state = bit32.band(seed, 0xFFFFFFFF) }, Rng)
end

-- Next raw 32-bit unsigned integer.
function Rng.nextU32(self: Rng): number
	self._state = bit32.band(self._state + 0x6D2B79F5, 0xFFFFFFFF)
	local t = self._state
	t = imul(bit32.bxor(t, bit32.rshift(t, 15)), bit32.bor(t, 1))
	t = bit32.bxor(t, bit32.band(t + imul(bit32.bxor(t, bit32.rshift(t, 7)), bit32.bor(t, 61)), 0xFFFFFFFF))
	return bit32.bxor(t, bit32.rshift(t, 14))
end

-- A float in [0, 1).
function Rng.next(self: Rng): number
	return self:nextU32() / 4294967296
end

-- An integer in [min, max], inclusive.
function Rng.int(self: Rng, min: number, max: number): number
	assert(max >= min, "max must be >= min")
	return min + math.floor(self:next() * (max - min + 1))
end

function Rng.pick<T>(self: Rng, list: { T }): T
	return list[self:int(1, #list)]
end

-- Fisher-Yates shuffle, in place.
function Rng.shuffle<T>(self: Rng, list: { T })
	for i = #list, 2, -1 do
		local j = self:int(1, i)
		list[i], list[j] = list[j], list[i]
	end
end

-- A new generator whose sequence is independent of this one's future draws.
function Rng.fork(self: Rng, salt: number): Rng
	return Rng.new(bit32.bxor(self:nextU32(), imul(salt, 0x9E3779B1)))
end

return Rng
```

The tricky part is `imul`. Mulberry32 multiplies 32-bit integers and keeps the low 32 bits, as C does. Multiplying two 32-bit numbers directly in Luau can need 64 bits of precision, more than a `number` holds exactly (53 bits), so the low bits would be wrong. `imul` splits each number into 16-bit halves, multiplies the halves (each product fits easily) and recombines them, which is exactly how the multiplication works on paper. A test checks the first three outputs for seed 0 against the reference C implementation.

Then the property framework:

```luau
--!strict
-- Property: property-based testing with shrinking.
-- A property is checked on many generated inputs; a failure is shrunk to a
-- small counterexample before it is reported.
-- Runs in any Luau.
local Rng = require("./Rng")

export type Gen<T> = {
	generate: (rng: Rng.Rng, size: number) -> T,
	shrink: (value: T) -> { T },
}

export type Report = { ok: boolean, runs: number, counterexample: any?, message: string? }

local Property = {}
local Gen = {}
Property.Gen = Gen

function Gen.int(min: number, max: number): Gen<number>
	return {
		generate = function(rng, _size)
			return rng:int(min, max)
		end,
		shrink = function(n)
			-- Move towards the value closest to zero inside the range.
			local target = math.clamp(0, min, max)
			if n == target then
				return {}
			end
			local out = { target }
			local half = target + (n - target) // 2
			if half ~= target and half ~= n then
				table.insert(out, half)
			end
			table.insert(out, if n > target then n - 1 else n + 1)
			return out
		end,
	}
end

function Gen.array<T>(item: Gen<T>, maxLength: number): Gen<{ T }>
	return {
		generate = function(rng, size)
			local length = rng:int(0, math.min(maxLength, size))
			local out = table.create(length)
			for i = 1, length do
				out[i] = item.generate(rng, size)
			end
			return out
		end,
		shrink = function(list)
			local out = {}
			-- First try removing each element, then shrinking each element.
			for i = 1, #list do
				local shorter = table.clone(list)
				table.remove(shorter, i)
				table.insert(out, shorter)
			end
			for i, value in list do
				for _, smaller in item.shrink(value) do
					local copy = table.clone(list)
					copy[i] = smaller
					table.insert(out, copy)
				end
			end
			return out
		end,
	}
end

-- Combines generators into a generator of a table with the same keys.
function Gen.record(fields: { [string]: Gen<any> }): Gen<{ [string]: any }>
	local keys = {}
	for k in fields do
		table.insert(keys, k)
	end
	table.sort(keys)
	return {
		generate = function(rng, size)
			local out = {}
			for _, k in keys do
				out[k] = fields[k].generate(rng, size)
			end
			return out
		end,
		shrink = function(rec)
			local out = {}
			for _, k in keys do
				for _, smaller in fields[k].shrink(rec[k]) do
					local copy = table.clone(rec)
					copy[k] = smaller
					table.insert(out, copy)
				end
			end
			return out
		end,
	}
end

local function holds<T>(prop: (T) -> boolean, value: T): (boolean, string?)
	local ok, result = pcall(prop, value)
	if not ok then
		return false, tostring(result)
	end
	if result == false then
		return false, "property returned false"
	end
	return true, nil
end

-- Runs prop on `runs` generated values. Sizes grow from 1 to 100 so small
-- cases are tried first. On failure, shrinks greedily for up to 1000 steps.
function Property.check<T>(gen: Gen<T>, prop: (T) -> boolean, runs: number?, seed: number?): Report
	local count = runs or 200
	local rng = Rng.new(seed or 12345)
	for i = 1, count do
		local size = math.min(100, i)
		local value = gen.generate(rng, size)
		local ok, message = holds(prop, value)
		if not ok then
			local steps = 0
			local improved = true
			while improved and steps < 1000 do
				improved = false
				for _, candidate in gen.shrink(value) do
					steps += 1
					local cOk, cMessage = holds(prop, candidate)
					if not cOk then
						value, message = candidate, cMessage
						improved = true
						break
					end
				end
			end
			return { ok = false, runs = i, counterexample = value, message = message }
		end
	end
	return { ok = true, runs = count }
end

return Property
```

#### Walkthrough: a property test finds a real bug

Rift Raiders stacks items: 25 scrap metal with a stack limit of 10 is three stacks, 10, 10 and 5. Here is a first version of the stacking function, and the fixed one:

```luau
--!strict
-- Stacking: adds items to an inventory's stacks of one item type.
-- Two versions: the first has a bug that a property test finds (Chapter 4).
-- Runs in any Luau.

local Stacking = {}

-- BUGGY: fills the last stack, then puts everything else in ONE new stack,
-- which can exceed maxStack when count is large.
function Stacking.addBuggy(stacks: { number }, count: number, maxStack: number): { number }
	local out = table.clone(stacks)
	local last = #out
	if last > 0 and out[last] < maxStack then
		local room = maxStack - out[last]
		local moved = math.min(room, count)
		out[last] += moved
		count -= moved
	end
	if count > 0 then
		table.insert(out, count)
	end
	return out
end

-- Correct: fills every partial stack, then opens as many new stacks as needed.
function Stacking.add(stacks: { number }, count: number, maxStack: number): { number }
	assert(maxStack >= 1 and count >= 0, "bad arguments")
	local out = table.clone(stacks)
	for i, size in out do
		if count == 0 then
			break
		end
		local moved = math.min(maxStack - size, count)
		if moved > 0 then
			out[i] = size + moved
			count -= moved
		end
	end
	while count > 0 do
		local moved = math.min(maxStack, count)
		table.insert(out, moved)
		count -= moved
	end
	return out
end

return Stacking
```

A unit test for the buggy version might check "adding 3 to stacks {4} gives {7}" and pass. The bug only appears when more items arrive than fit in one new stack. The property says what must always be true:

1. Nothing is lost or created: the sum of stacks after equals the sum before plus the count.
2. No stack is empty or over the limit.

The generator makes a record with up to five existing stacks (each 1 to 10) and a count from 0 to 40. Running the property against `addBuggy`:

- Somewhere in the first few runs, a case like `{ stacks = { 3, 7 }, count = 38 }` fails: the buggy code fills the 7 up to 10 and then puts 35 in a single new stack.
- Shrinking removes stacks one at a time while the property still fails, then moves the count towards zero while it still fails.
- The report is `{ stacks = {}, count = 11 }`: no existing stacks, one item more than a stack holds. That is the bug in its plainest form.

```luau
local Spec = require("./Spec")
local Property = require("./Property")
local Stacking = require("./Stacking")
local Rng = require("./Rng")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect
local Gen = Property.Gen

local MAX = 10
local function sum(list) local s = 0 for _, v in list do s += v end return s end

-- The property: nothing is lost or created, and no stack is over the limit.
local function stackingIsSafe(add)
	return function(case)
		local before = {}
		for i, v in case.stacks do before[i] = v end
		local after = add(before, case.count, MAX)
		if sum(after) ~= sum(case.stacks) + case.count then return false end
		for _, size in after do
			if size < 1 or size > MAX then return false end
		end
		return true
	end
end

local cases = Gen.record({ stacks = Gen.array(Gen.int(1, MAX), 5), count = Gen.int(0, 40) })

describe("Rng", function()
	it("is deterministic for a seed", function()
		local a, b = Rng.new(42), Rng.new(42)
		for _ = 1, 100 do expect(a:nextU32()).toBe(b:nextU32()) end
	end)
	it("matches the reference mulberry32 sequence", function()
		-- First three outputs for seed 0, from the C reference implementation.
		local r = Rng.new(0)
		expect(r:nextU32()).toBe(1144304738)
		expect(r:nextU32()).toBe(1416247)
		expect(r:nextU32()).toBe(958946056)
	end)
	it("produces ints in range with roughly even counts", function()
		local r = Rng.new(7)
		local counts = { 0, 0, 0, 0 }
		for _ = 1, 40000 do
			local v = r:int(1, 4)
			counts[v] += 1
		end
		for _, c in counts do expect(math.abs(c - 10000)).toBeLessThan(400) end
	end)
end)

describe("Property testing of stacking", function()
	it("finds and shrinks the bug in addBuggy", function()
		local report = Property.check(cases, stackingIsSafe(Stacking.addBuggy), 200, 1)
		expect(report.ok).toBe(false)
		-- The smallest failure: no stacks, and one more item than fits in a stack.
		expect(report.counterexample).toEqual({ stacks = {}, count = 11 })
	end)
	it("passes 2,000 cases for the fixed version", function()
		local report = Property.check(cases, stackingIsSafe(Stacking.add), 2000, 1)
		expect(report.ok).toBe(true)
	end)
end)
Spec.run()
```

All five tests pass: the property catches and shrinks the bug in `addBuggy`, and the fixed `add` survives 2,000 generated cases.

Good properties for game code:

- **Conservation**: items, currency and players are neither created nor destroyed (inventories, trades, matchmaking).
- **Round trips**: decoding what you encoded gives back the original (network packets in Chapter 6, save data).
- **Bounds**: values stay inside limits (health between 0 and max, stacks within the limit).
- **Equivalence**: a fast implementation gives the same answer as a slow, obviously correct one (the ECS query in Chapter 5 against a plain loop).
- **Idempotence**: doing it twice is the same as once (granting a purchase receipt, applying a migration).

### 4.6 Golden tests for generated content

Procedural generation (Chapter 14) produces large outputs, such as a whole rift layout from a seed. Writing expectations by hand is impractical, but you still want to know when the output changes. A **golden test** saves the output for a few fixed seeds to a file the first time, and later compares against it. When the generator changes on purpose, a person reviews the difference and updates the files. When it changes by accident (someone reordered two random draws), the test catches it.

Golden tests are why `Rng` must be stable: the same seed must give the same layout in a year's time, or saved "daily rift" seeds would generate different maps for players who share them.

### 4.7 Testing services with fakes

A service such as `ProfileService` is tested by constructing it with fakes instead of adapters. Chapter 9 does this in full; the outline:

```luau
--!strict
-- tests/ProfileService.spec.luau (outline)
local Spec = require("./Spec")
local FakeDataStore = require("./FakeDataStore")
local FakeClock = require("./FakeClock")
local ProfileStore = require("./ProfileStore")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

describe("ProfileStore", function()
	it("refuses to load a profile another server holds", function()
		local store, clock = FakeDataStore.new(), FakeClock.new(1000)
		local serverA = ProfileStore.new(store, clock, "server-a")
		local serverB = ProfileStore.new(store, clock, "server-b")
		expect(serverA:load("user_1").ok).toBe(true)
		expect(serverB:load("user_1").ok).toBe(false)
	end)
end)

Spec.run()
```

The fake makes two "servers" share one store inside a single test, which is impossible to arrange reliably in Studio.

### 4.8 Tests inside Roblox

Some code can only be tested inside the engine: adapters, physics queries, instance cleanup. Two frameworks are widely used:

- **Jest-Lua** is a Luau port of JavaScript's Jest, maintained by the jsdotlua project and used by Roblox itself. Install it with Wally as dev dependencies (`jsdotlua/jest` and `jsdotlua/jest-globals`), write `*.spec` modules using `it` and `expect` from `JestGlobals`, and start the run with `runCLI` from a script. It needs the `debug.loadmodule` API, which its documentation explains how to enable for Studio.
- **TestEZ**, Roblox's older framework, is still found in many codebases. New projects should prefer Jest-Lua.

Inside Studio, run engine tests from a plugin or a Script in `ServerStorage/Tests` that you enable only in a test place. Never leave test runners in the shipped place.

### 4.9 Running Roblox tests from CI with Open Cloud

Open Cloud's Luau execution API runs a script inside a real Roblox server for a given place version and returns its result. That lets CI run engine tests on the test place after each build:

1. The CI job saves the built place to the test place with `"published": false` (Chapter 3). The response gives the new version number.
2. It starts a task with `POST https://apis.roblox.com/cloud/v2/universes/{universeId}/places/{placeId}/versions/{versionId}/luau-execution-session-tasks`, sending a JSON body whose `script` field holds a short test runner, and the API key in the `x-api-key` header. The key needs the `universe.place.luau-execution-session:write` scope.
3. It polls the returned task until `state` is `COMPLETE` or `FAILED`, then reads `output.results` and, if needed, the task's logs.

The runner script is ordinary Luau that requires the tests and returns a summary:

```luau
--!strict
-- scripts/cloud-test-runner.luau, sent as the task's script (Studio)
local ServerStorage = game:GetService("ServerStorage")
local results = { passed = 0, failed = 0, failures = {} }

for _, module in ServerStorage.Tests.Engine:GetChildren() do
	if module:IsA("ModuleScript") then
		local ok, err = pcall(function()
			local suite = require(module) :: any
			suite.run() -- each engine suite exposes run(), which raises on failure
		end)
		if ok then
			results.passed += 1
		else
			results.failed += 1
			table.insert(results.failures, module.Name .. ": " .. tostring(err))
		end
	end
end

return results
```

Facts from the API documentation that shape how you use it:

- Scripts can be up to 4 MB and run for up to 5 minutes. Return values can be up to 4 MB once serialised.
- Physics does not run, and the place's own server scripts do not start automatically. Tests must set up what they need.
- Changes to the data model are not saved back to the place.
- Engine calls that touch cloud data, such as DataStores, are real. Run these tests only against a **test experience** whose data stores hold no player data.
- At most ten unfinished tasks per place at once, and creating tasks is rate limited (five per minute per API key owner), so run one task that executes the whole suite rather than one task per test.

### 4.10 Multiplayer and load testing

Networking bugs appear only with several players. Studio's **Test** tab can start a local server with several clients (**Clients and Servers**), which is enough to test trades, squads and replication by hand. For latency, Studio's network simulation settings add delay and packet loss to test clients, which is how you check the prediction code in Chapter 8 under realistic conditions.

Load testing a full server (does a 40-player server hold 60 frames per second during a rift collapse?) has no complete local substitute. Rift Raiders does three things:

1. **Bots on the server.** A test-only service spawns fake players as NPC characters driven by the same input code paths as real players, to stress the server's simulation and networking.
2. **Soak tests on the test experience.** The team plays the test place together for an hour before a major release, with the MicroProfiler and memory stats recorded (Chapter 11).
3. **Gradual rollout.** New server code is published to the live place on a quiet day, and the team watches crash rates and server frame times before the weekend.

### 4.11 Keeping tests healthy

- **A red build stops the line.** If `main` fails CI, fixing it comes before any new work.
- **Fix or delete flaky tests the day they flake.** A flaky test is a bug in either the test or the code; both are worth knowing.
- **Tests are reviewed like code.** A pull request that adds a feature without tests, or changes a test to make it pass, gets a question in review.
- **Speed is a feature.** The 119 unit tests in this book's chapters run in under four seconds together; the slow ones are a handful of simulations (the economy, A/B statistics and the whole-rift test in Chapter 17), which take most of the full suite's 45 seconds. Keep the fast tests fast and tag the slow ones, so developers run the fast set on every save and CI runs everything. If the suite gets slow, people stop running it locally.

### 4.12 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Using `math.random` or `Random.new()` unseeded in tests | Tests pass or fail at random | Seeded `Rng` everywhere in tests |
| Tests that read the real clock | Fail at midnight, on month boundaries, in other time zones | Inject a clock; use a fake |
| Mocks that assert on every call | Refactors break tests even when behaviour is correct | Fakes, and assertions on outcomes |
| Engine tests against the live experience | Test code writes to real players' data | A separate test experience |
| Test runner left in the shipped place | Players can trigger test code; extra attack surface | Tests in `ServerStorage`, test runners only in test builds |
| Only happy-path tests | Edge-case bugs ship | Property tests and explicit edge cases |
| One test checking five behaviours | A failure does not say what broke | One behaviour per test, named as a sentence |

### Exercises

1. **`toContain`.** Add an `expect(list).toContain(value)` matcher to `Spec` that passes if any element of the array is `toEqual` to `value`, with a clear failure message. Write two tests for it.
2. **A generator for strings.** Write `Gen.string(alphabet, maxLength)` with shrinking (shorter strings first, then earlier alphabet letters). Use it to check the property that `Check.string(20)` accepts exactly the strings of length 20 or less made of ASCII letters.
3. **Round-trip property.** Write a property test for a pair of functions `encodeList(list) -> string` and `decodeList(s) -> list` that join integers with commas and read them back. Use it to find the bug in a decoder that reads the numbers with `string.gmatch(s, "%d+")`, and report the counterexample it shrinks to.
4. **Shrinking towards a range.** `Gen.int(5, 50)` shrinks towards 5, not 0. Explain why, using the code, and write a test showing that a property "n < 20" on `Gen.int(5, 50)` shrinks to exactly 20.
5. **Fake clock in a cooldown.** Using the `Cooldown` class from Section 1.7 and a fake clock, write tests that a 2-second cooldown is ready at 0, not ready at 1.99, and ready again at exactly 2.

## Chapter 5: Entity component systems and data-oriented design

A rift in Rift Raiders can hold 300 drones, 2,000 projectiles, 150 loot crates and a few hundred pickups, all changing every frame. Written as one object per thing, with a class hierarchy (`Enemy`, then `FlyingEnemy`, then `ShieldedFlyingEnemy`), the code becomes rigid: a "shielded crate" needs a new class, and every per-frame update walks thousands of scattered tables. An **entity component system** (ECS) organises the same game differently: things are just ids, their data lives in per-component arrays, and behaviour lives in systems that process every entity with a given set of components.

This chapter builds a small ECS from scratch so you understand exactly what libraries such as jecs and Matter do, measures it honestly against plain objects, and then uses it for Rift Raiders' drones. One finding is worth stating up front: **a naive ECS can be slower than plain objects.** The benefits come from the data layout and from how flexible the design is, and you only get the speed if your hot loops are written to use the layout.

### 5.1 Entities, components and systems

- An **entity** is an id, a number, and nothing else. It has no methods and no data of its own.
- A **component** is one kind of data an entity can have: `Position`, `Velocity`, `Health`, `Target`, `Shielded`. A component with no data (just presence) is a **tag**.
- A **system** is a function that runs every frame (or on some schedule) over every entity that has a particular set of components. `MovementSystem` processes everything with `Position` and `Velocity`; `ShieldSystem` processes everything with `Health` and `Shielded`.

A shielded crate is then not a new class. It is an entity with `Position`, `Health`, `Loot` and `Shielded`, and every system that cares about any of those handles it automatically. Adding a "burning" status to anything, drones, crates or players, is one component and one system.

### 5.2 Why layout matters

A modern CPU is far faster at arithmetic than at fetching memory, so it reads memory in chunks and guesses what you will read next. Walking an array in order is the best case: every fetch brings in the next values too. Following a pointer to a different table for each object is the worst case: each object can be anywhere.

Luau tables are not C structs, and a Luau array of `vector` values is still an array of references in most cases, so the effect in Luau is smaller than in C++ engines. It is still real, and there is a second, Luau-specific win: a loop that touches two parallel arrays does fewer table lookups than a loop that calls a method on each object, because each method call looks up the method through `__index`, sets up a call frame and looks up two fields by name.

The measurements in Section 5.6 put numbers on both effects.

### 5.3 Sparse sets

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

### 5.4 Entity ids and generations

Entity ids get reused. If a drone (id 42) is destroyed and a loot crate later gets id 42, any system still holding "42" as its target would now be targeting a crate. The fix is a **generation**: each entity slot has a counter that goes up when the entity is destroyed, and the id combines slot and generation. The World in this chapter uses `id = index + generation * 2^20`, giving about a million live entities. The old drone was `42 + 0 * 2^20`; the crate is `42 + 1 * 2^20`; the stale id no longer matches, and `world:alive(oldId)` returns `false`.

### 5.5 The World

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

### 5.6 Measuring honestly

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

#### Archetypes

Production ECS libraries avoid the per-entity sparse lookups by storing entities in **archetypes**: tables of entities that have exactly the same set of components, with one column per component. A query finds the archetypes that contain all its components and walks their columns directly, like the plain-array case above. Adding or removing a component moves the entity to another archetype, which is slower than a sparse-set add. Archetypes win when components change rarely and queries run often, which is most games.

jecs is a widely used archetype ECS for Luau, available on Wally. Matter is an older, popular sparse-set-style ECS with good debugging tools. The World in this chapter is smaller and easier to read than either; if your profile shows ECS iteration as a cost, switching to jecs is the next step. Its API uses the same ideas: `world:component()`, `world:entity()`, `world:set`, `world:get`, `world:query`, plus relationship pairs. Check its documentation for the current API, which changes between versions.

### 5.7 Systems and their order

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

### 5.8 Connecting the ECS to Roblox instances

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

### 5.9 When not to use an ECS

An ECS is a tool for many similar things changing every frame. It is the wrong tool for:

- **Unique, rich objects with complex lifecycles**: the round state machine, a player's trade session, the matchmaker. These are services or objects (Chapter 2), not entities.
- **Small counts.** Ten NPCs do not need an ECS; a list of objects is clearer.
- **Anything already modelled well by Roblox instances.** UI, sounds and physics-driven props are fine as instances.

Rift Raiders uses the ECS for drones, projectiles, pickups and status effects, and plain services for everything else. The two meet at clear points: a service spawns entities, and a system fires a typed signal when something notable happens (a drone died, carrying loot), which services listen to.

### 5.10 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Holding entity ids without checking `alive` | A recycled id makes systems act on the wrong entity | Generations, and `alive` checks on stored references |
| Despawning in the middle of the system order | Later systems in the frame see a half-removed entity | Mark `Dead`; despawn in a final cleanup system |
| Using the generic query for the hottest loop | Five times slower than plain objects | `view` and in-place writes for the few hot systems |
| A component per field (`PosX`, `PosY`, `PosZ`) | Three lookups instead of one | Group data that is always used together (`vector`) |
| Storing Roblox instances as the source of truth | Every read crosses into the engine; logic cannot run outside Studio | ECS data is truth; instances are a rendered view |
| Systems that depend on load order | Behaviour changes when a file is renamed | One explicit system order list |
| An ECS for a handful of objects | More code, no gain | Plain objects or a service |

### Exercises

1. **A status effect.** Add a `Burning` component holding `{ damagePerSecond: number, secondsLeft: number }` and a `burn` system that deals damage to `Health` each frame and removes `Burning` when it runs out. It must work on drones, crates and anything else with `Health`. Write tests for a drone that burns to death and a crate that survives.
2. **Query count.** Add `World.queryCount(self, ...)` returning how many entities match, without allocating a result table. Test it against counting with the iterator.
3. **Hot projectiles.** Rewrite `Systems.expire`'s lifetime loop against `view` so it decrements lifetimes in place, and marks expired entities `Dead`. Explain why it is safe to call `world:set(e, c.Dead, true)` while walking `Lifetime`'s arrays but not safe to call `world:remove(e, c.Lifetime)`.
4. **Generations overflow.** With `2^20` slots and generations stored in the rest of a Luau number, how many times can one slot be reused before ids stop being exact integers? Show the arithmetic, and say whether Rift Raiders needs to worry.
5. **Benchmark it yourself.** Extend the benchmark with a fifth approach: objects stored in an array, updated by a plain function `update(drone, dt)` instead of a method. Predict whether it is faster than the method version, run it, and explain the result.

## Chapter 6: Networking deep dive: replication, remotes and bandwidth

Every byte a server sends costs something: the player's data plan, the server's outgoing bandwidth, and above all time, because a full network link queues messages behind each other and the game feels laggy long before anything is "broken". Chapter 8 of the first book covered remotes and what replicates on its own. This chapter is about doing it at scale: what the engine sends for you and what it costs, how to measure traffic, how to pack data into compact binary messages with buffers, how to send only what changed with delta snapshots, and how to send each player only what is near them.

The goal for Rift Raiders is concrete: 300 drones moving in a rift, replicated to every player in the zone, inside a budget that leaves room for everything else.

### 6.1 What the engine already replicates

Roblox replicates the data model from server to clients automatically: when the server creates an instance in `Workspace` or `ReplicatedStorage`, or changes a property or attribute on one, clients receive the change. That is the right tool for most things, but it has costs worth knowing:

- **Every property change is a message.** A server script that sets a drone model's `CFrame` 60 times a second sends 60 updates a second to every client that has that model, for every drone.
- **Physics is replicated separately.** Unanchored parts simulated by the server send their physics state on their own schedule; parts owned by a client send theirs from that client (Chapter 7 explains why server authority changes this).
- **Instance creation is expensive.** Creating a model sends its whole tree. Destroying and recreating models for pooled effects is much more expensive than moving them.
- **Streaming limits what each client has.** With `StreamingEnabled` (required for server authority and recommended for any large map), clients only receive instances within their streaming radius. A client cannot see, or be sent, a drone model it has not streamed in.

So the engine's replication is good for things that change rarely (map pieces, doors, scoreboards, attributes), and wasteful for many small things that change every frame. For those, Rift Raiders replicates **data**, not instances: the server sends compact snapshots of drone state, and each client creates and moves its own drone models locally.

### 6.2 Measuring network traffic

You cannot manage what you do not measure. Three tools:

1. **The Developer Console's network view** (press F9 in a running game, or open it from the settings menu) shows data sent and received per second, on the client and, for developers, on the server. Watch it during a busy moment, not an idle one.
2. **Studio's network statistics** while testing with **Clients and Servers** show the same numbers per test client.
3. **Your own counters.** Wrap every remote send in one module (Section 6.8) and count bytes per remote per second. The engine cannot tell you which feature is expensive; your counters can.

Rift Raiders sets itself a budget per client for steady gameplay and treats it as a test: the networking budget is a number on a dashboard, like frame time. A budget makes trade-offs explicit. If drones take 60 percent of it, a new feature has to justify the rest.

### 6.3 What remote arguments cost

`RemoteEvent:FireClient(player, ...)` serialises its arguments. The exact format is internal to Roblox and can change, but its broad behaviour is documented and observable:

- **Each value carries a type tag** before its data. Many small arguments cost more than one packed argument.
- **Tables are sent key by key.** A dictionary of 300 entries, each a table with five named fields, sends every field name for every entry, 1,500 strings.
- **Mixed tables lose data.** A table with both array entries and string keys, or with non-string, non-integer keys, is not sent as you expect. Keep remote tables either pure arrays or pure string-keyed dictionaries.
- **Metatables are stripped**, and functions cannot be sent.
- **Instances are sent as references.** The receiver gets the same instance only if it already exists on the receiver's side; otherwise the argument arrives as `nil`. With streaming, a model far from the player may not exist on that client.
- **Buffers are sent as bytes**, and the engine compresses some argument types, including buffers. A buffer is the most compact way to send structured data.

`UnreliableRemoteEvent` has one more rule: an event whose payload is larger than 1,000 bytes is dropped. Because of compression you cannot always know the final size before sending, so keep unreliable messages comfortably under the limit.

### 6.4 Binary messages with buffers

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

### 6.5 Snapshots and delta compression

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

#### Walkthrough: the snapshot pipeline in Rift Raiders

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

### 6.6 Interest management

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

### 6.7 Reliable and unreliable, side by side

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

### 6.8 One outbox per client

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

### 6.9 Code generators: Zap and Blink

Writing encoders and decoders by hand is fine for a few message types and tedious for fifty. Two community tools, Zap and Blink, generate them: you describe each event's fields in a small schema language, and the tool writes buffer-based Luau code for both sides, with validation, so the server's decoder rejects malformed input. Both are well regarded; if Rift Raiders had a hundred event types, it would use one. The ideas in this chapter (types sized to the data, varints, quantisation, deltas) are what those generators do for you, and knowing them lets you read and debug what they produce.

### 6.10 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Setting a part's `CFrame` from the server every frame for many parts | Bandwidth grows with parts times frame rate times players | Replicate data at a lower rate; let clients move their own models |
| Sending dictionaries of tables through remotes | Every field name is sent for every entry | Arrays, or a buffer |
| Unreliable messages near 1,000 bytes | Some are dropped silently | Keep under about 900; fall back to reliable when larger |
| Comparing raw floats to detect changes | Endless "changes" that decode identically; baselines drift | Quantise first, compare quantised values |
| Trusting a client's acknowledgement blindly | A lying client makes the server build deltas against nothing | Accept only sequences the server sent and remembers |
| Deltas over unreliable remotes against an unacknowledged baseline | One lost message corrupts every later state | Delta only against acknowledged baselines |
| Instances as remote arguments with streaming on | The argument arrives as `nil` if the client has not streamed it in | Send ids or data, not instance references, for streamed content |

### Exercises

1. **Bit-packed flags.** The snapshot's flags byte uses three bits. Use the remaining five bits to send a `state` field with values 0 to 31 (idle, chasing, attacking and so on) without any extra byte, and update the tests. Use `bit32.band` and `bit32.lshift` or `buffer.writebits`.
2. **Sequence comparison.** Write `isNewer(a, b)` for 16-bit sequence numbers that wrap at 65535 (as in Section 6.7) and test it at the wrap point: 2 is newer than 65530, and 65530 is not newer than 2.
3. **Yaw in one byte.** Drones also have a heading (yaw) from 0 to 360 degrees. Encode it in one byte, decode it, and state the worst-case error in degrees. Explain why wrapping matters when interpolating between 359 degrees and 1 degree.
4. **Interest hysteresis.** Write a pure function `updateInterest(current, positions, playerPos, inner, outer)` that returns the new set of visible ids, using the 250/300-stud rule from Section 6.6. Test that an entity at 280 studs stays visible if it was visible and is not added if it was not.
5. **Budget arithmetic.** A client in a busy zone receives deltas of about 250 bytes at 20 per second, a full snapshot of 3,200 bytes every 30 seconds on average (zone changes, lost baselines), and 2 kilobytes per second of other traffic. Ignoring packet headers, what is its average receive rate in kilobytes per second? Which single change would cut it most?

## Chapter 7: Server authority and anti-exploit design

Chapter 9 of the first book taught the defensive basics: validate every remote argument, rate-limit, sanity-check movement, never trust the client. That is enough for a small game. A popular competitive game attracts people who will spend weeks on it: they read your client code, replay your remotes with altered arguments, move their character through walls and fire at targets they cannot see. This chapter is about designing so that those attacks have nothing to grab: making the server the only source of truth with Roblox's server authority model, validating what the client still reports with lag compensation, closing the race conditions that duplicate items, and responding to cheaters without banning honest players on bad connections.

### 7.1 The threat model

Be precise about what an exploiter controls. On their own device, they control everything:

- **Every client script**: they can read it, change it, stop it or run their own code alongside it.
- **Every remote call from their client**: they can call any `RemoteEvent` or `RemoteFunction` that exists on their side, with any arguments, at any rate, in any order, including calls your UI never makes.
- **Physics they own**: under the classic model, the client simulates its own character and sends its position, so it can move the character anywhere.
- **What they see**: they can read any instance replicated to them, including a hidden loot crate's contents if the contents were replicated, and draw it on screen.
- **Timing**: they can delay, replay and reorder their own messages.

They do **not** control the server, other clients, or data the server never sends them. Every defence in this chapter follows from that list: move decisions to the server, send clients only what they need, and treat every message from a client as a claim to be checked.

### 7.2 The server authority model

Since 2026, Roblox has offered a fundamentally stronger option: the **server authority model**. Under it, the server is the single source of truth for the simulation, including characters. Clients send only their **inputs** (which buttons are pressed, which way the stick points), never their positions. The server simulates the result, so a client cannot claim to be somewhere it is not: there is no position message to fake.

The obvious cost of that design is latency. If your character only moved when the server said so, every key press would take a round trip to feel. The model hides it with **client prediction**:

1. The client runs the same simulation code as the server, a few frames ahead of the last state it received, so its own character responds instantly.
2. When the authoritative state for a past frame arrives, the client compares it with what it predicted for that frame.
3. If they differ (a **misprediction**: another player shoved you, or latency changed, or the server ran logic the client did not), the client **rolls back** to the authoritative state, replays its inputs since then, and **resimulates** forward. Small corrections are invisible; large ones look like a snap.

Turning it on is a property on `Workspace`: set `AuthorityMode` to `Enum.AuthorityMode.Server`. That also sets the other properties the model needs: `NextGenerationReplication`, `PlayerScriptsUseInputActionSystem`, `UseFixedSimulation` and `StreamingEnabled` enabled, and `SignalBehavior` set to `Deferred`.

The model changes how you write gameplay code. The essentials, from Roblox's documentation:

| Rule | Why |
| --- | --- |
| Put core gameplay in a function bound with `RunService:BindToSimulation(fn)`, in a module required by both server and client | The same code must run on both sides, and again during resimulation |
| Read input through `InputAction`s in `InputContext`s parented under each `Player` | Inputs are what the client sends; the engine needs to know who owns each context |
| Use `time()` inside bound functions, not `os.clock()`, `tick()` or `os.time()` | `time()` is synchronised fixed-step simulation time and rewinds during resimulation; the others do not |
| Store custom simulation state in attributes, written only inside bound functions | Attributes on predicted instances are compared and rolled back; a mismatch triggers a rollback |
| Do not `Destroy` or reparent existing instances inside bound functions | It errors. Record the intent in an attribute and act on it in `RunService.PostSimulation` |
| Play visual and sound effects from a separate render-step function | Effects of mispredicted events may need to be hidden or undone |
| Avoid `UserInputService.InputBegan` for simulation input | It is not part of the predicted input stream |

There are limitations to plan around. Tools are not fully supported (`Humanoid:EquipTool` and `UnequipTools` lack simulation access), so equipment is built by cloning and welding models inside the simulation and tracking what is equipped with an attribute. Client network ownership is not allowed. Only the first 64 attributes on an instance replicate, with names up to 50 characters and string values up to 50 characters.

#### Walkthrough: Rift Raiders' dash under server authority

Rift Raiders gives players a dash: press a key, burst forward, two-second cooldown. Under the classic model, the client applied the dash and the server checked the resulting movement (Section 7.4). Under server authority, the dash is simulation code:

1. In `ReplicatedStorage/Inputs`, create an `InputContext` named `Gameplay` with an `InputAction` named `Dash` (type Bool) and its `InputBinding`s for keyboard, gamepad and a touch button.
2. On the server, clone the folder into each player as they join, as Roblox's guide shows:

```luau
--!strict
-- ServerScriptService/Server/InputSetup (Studio, server authority)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local inputs = ReplicatedStorage:WaitForChild("Inputs")

Players.PlayerAdded:Connect(function(player)
	inputs:Clone().Parent = player
end)
```

3. Write the simulation in a module that both sides require and initialise:

```luau
--!strict
-- ReplicatedStorage/Shared/Sim/DashSimulation (Studio, server authority)
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local DASH_SPEED = 70
local COOLDOWN = 2

local DashSimulation = {}

function DashSimulation.initialize()
	RunService:BindToSimulation(function(_deltaTime: number)
		local now = time() -- simulation time: rewinds during resimulation
		for _, player in Players:GetPlayers() do
			local character = player.Character
			local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
			local inputs = player:FindFirstChild("Inputs")
			local context = inputs and inputs:FindFirstChild("Gameplay")
			local dash = context and context:FindFirstChild("Dash") :: InputAction?
			if character and root and dash and dash:GetState() == true then
				local readyAt = (character:GetAttribute("DashReadyAt") :: number?) or 0
				if now >= readyAt then
					character:SetAttribute("DashReadyAt", now + COOLDOWN)
					root.AssemblyLinearVelocity = root.CFrame.LookVector * DASH_SPEED
				end
			end
		end
	end)
end

return DashSimulation
```

4. Call `DashSimulation.initialize()` from the server's boot script and from the client's.

What this gains: the cooldown is an attribute written only by simulation code, so the client predicts it but cannot change it; the velocity is applied by simulation code on the server too, so the authoritative result is the server's; and an exploiter who sends "dash pressed" every frame gets exactly one dash every two seconds, because the server's simulation ignores the rest. There is no "dash" remote to abuse and no position to fake.

The dash's whoosh sound and particle trail are played from a client `PreRender` handler that watches `DashReadyAt` change, not from inside the bound function, so a mispredicted dash (the server says you were stunned) can cancel its effect.

### 7.3 When the client still reports things

Server authority covers the simulation. Some games, or parts of games, still take reports from the client:

- **Places not using server authority**, for example because they depend on tools or on client network ownership. Characters are then client-simulated and the server must check movement (Section 7.4).
- **Aim.** Even under server authority, a hitscan weapon's aim is a client input, and the shot happens at the moment the player saw the target, which on their screen was in the past (Section 7.5).
- **Requests**: buy, trade, craft, equip. These are always client-initiated and always need the checks from the first book's Chapter 9: validate types and ranges (now with `Check`, Chapter 1), rate-limit, and check that the request makes sense for the player's current state.

### 7.4 Movement validation with a tolerance budget

If the client owns its character, it reports positions, and the server must decide whether each move was possible. The naive check ("distance moved / time elapsed must not exceed walk speed") fails honest players: network jitter bunches updates together, so a player on a poor connection appears to move 10 studs in a tenth of a second, then not at all. Kicking them is worse than letting a cheater move slightly fast.

A **tolerance budget** solves both. Each check computes how far the player moved beyond what their speed allows. Excess is subtracted from a budget, and the budget refills slowly over time. A lag spike spends some budget once and recovers; a speed hack spends it continuously and runs out. Only then does the server correct the player (put them back), and after repeated corrections, flag a violation.

```luau
--!strict
-- MovementValidator: checks reported positions against a speed limit with a
-- tolerance budget, so a lag spike is forgiven but sustained speed is not.
-- Runs in any Luau.

export type Config = {
	maxSpeed: number, -- studs per second the character can legitimately move
	slack: number, -- extra studs forgiven per check (jitter, rounding)
	budgetMax: number, -- studs of excess that can build up before a violation
	budgetRegen: number, -- studs of budget restored per second
}

export type Verdict = "ok" | "corrected" | "violation"

local MovementValidator = {}
MovementValidator.__index = MovementValidator

type Fields = { config: Config, last: vector, lastTime: number, budget: number, strikes: number }
export type MovementValidator = setmetatable<Fields, typeof(MovementValidator)>

function MovementValidator.new(config: Config, start: vector, now: number): MovementValidator
	return setmetatable({ config = config, last = start, lastTime = now, budget = config.budgetMax, strikes = 0 }, MovementValidator)
end

-- Returns a verdict and the position the server accepts.
-- "corrected" means the move was too far: the player is put back.
function MovementValidator.check(self: MovementValidator, pos: vector, now: number): (Verdict, vector)
	local c = self.config
	local dt = math.max(0, now - self.lastTime)
	self.budget = math.min(c.budgetMax, self.budget + c.budgetRegen * dt)
	local allowed = c.maxSpeed * dt + c.slack
	-- Horizontal distance only: falling is fast and legitimate.
	local delta = pos - self.last
	local moved = vector.magnitude(vector.create(delta.x, 0, delta.z))
	local excess = moved - allowed
	if excess > 0 then
		self.budget -= excess
	end
	if self.budget < 0 then
		self.strikes += 1
		self.budget = 0
		self.lastTime = now
		return if self.strikes >= 3 then "violation" else "corrected", self.last
	end
	self.last = pos
	self.lastTime = now
	return "ok", pos
end

return MovementValidator
```

The design choices:

- **Horizontal distance only.** Falling from a cliff is fast and legitimate. Vertical speed is checked separately against gravity and jump height, if at all.
- **Corrections before punishment.** A correction puts the player back at their last accepted position, which makes a speed hack useless. Only repeated corrections count as a violation, so the server never punishes a single bad moment.
- **Numbers tuned from data.** Rift Raiders logs every correction with the player's ping for a week before turning on violations, then sets `budgetMax` so that fewer than one honest player in ten thousand is ever corrected.

The tests show the three behaviours: a minute of full-speed walking passes, a one-off 11-stud jump from lag is forgiven, and a sustained double-speed hack is corrected and then flagged.

### 7.5 Lag-compensated hit validation

A player sees other players where they were about 100 milliseconds ago: the time for the server's update to reach them, plus interpolation (Chapter 8). When they fire at a target on their screen, they are aiming at the past. If the server checks the shot against where the target is now, honest hits miss, and players rightly complain that the game is broken.

**Lag compensation** fixes this by rewinding. The server keeps, for each character, a short history of positions (the last second, sampled every frame). When a shot arrives claiming "fired at time `t`, from here, in this direction", the server:

1. Refuses claims with a time too far in the past (more than about 400 milliseconds, the most rewind Rift Raiders allows) or in the future.
2. Checks the claimed origin is near where the server has the shooter.
3. Looks up where the target was at time `t`, interpolating between samples.
4. Checks that the shot's ray passes within the target's hitbox radius of that rewound position.

```luau
--!strict
-- HitValidator: lag-compensated checks of client-reported hits.
-- The server records where each target was over the last second. When a
-- client says "I hit X at time t", the server rewinds X to time t and checks
-- that the shot ray actually passes through X's hitbox there.
-- Runs in any Luau.

local HitValidator = {}

export type Sample = { t: number, pos: vector }
export type History = { samples: { Sample }, head: number, size: number }

local CAPACITY = 64 -- about 1 second at 60 samples per second

function HitValidator.newHistory(): History
	return { samples = table.create(CAPACITY), head = 0, size = 0 }
end

function HitValidator.record(h: History, t: number, pos: vector)
	h.head = h.head % CAPACITY + 1
	h.samples[h.head] = { t = t, pos = pos }
	h.size = math.min(h.size + 1, CAPACITY)
end

-- Position at time t, interpolated between the two samples around it.
-- Returns nil if t is outside the recorded window.
function HitValidator.positionAt(h: History, t: number): vector?
	local newer: Sample? = nil
	for i = 0, h.size - 1 do
		local index = (h.head - 1 - i) % CAPACITY + 1
		local s = h.samples[index]
		if s.t <= t then
			if newer == nil then
				return if s.t == t then s.pos else nil -- t is in the future
			end
			local span = newer.t - s.t
			local alpha = if span > 0 then (t - s.t) / span else 0
			return s.pos + (newer.pos - s.pos) * alpha
		end
		newer = s
	end
	return nil -- older than the window
end

-- Distance from point p to the segment a-b.
function HitValidator.segmentDistance(a: vector, b: vector, p: vector): number
	local ab = b - a
	local lengthSq = vector.dot(ab, ab)
	local t = if lengthSq > 0 then math.clamp(vector.dot(p - a, ab) / lengthSq, 0, 1) else 0
	return vector.magnitude(a + ab * t - p)
end

export type ShotClaim = {
	origin: vector, -- where the shot started (client's muzzle)
	direction: vector, -- unit vector
	firedAt: number, -- the client's estimate of server time when it fired
}

export type Rules = {
	range: number,
	hitRadius: number, -- target hitbox radius plus tolerance
	maxRewind: number, -- seconds; claims older than this are refused
	shooterSlack: number, -- how far the origin may be from the server's shooter position
}

-- Returns true and nil, or false and a reason.
function HitValidator.validate(
	claim: ShotClaim,
	shooterPos: vector,
	target: History,
	now: number,
	rules: Rules
): (boolean, string?)
	local age = now - claim.firedAt
	if age < -0.05 or age > rules.maxRewind then
		return false, "shot time out of window"
	end
	if vector.magnitude(claim.origin - shooterPos) > rules.shooterSlack then
		return false, "origin too far from shooter"
	end
	local len = vector.magnitude(claim.direction)
	if math.abs(len - 1) > 0.01 then
		return false, "direction not normalised"
	end
	local targetPos = HitValidator.positionAt(target, math.min(claim.firedAt, now))
	if targetPos == nil then
		return false, "no history at that time"
	end
	local finish = claim.origin + claim.direction * rules.range
	if HitValidator.segmentDistance(claim.origin, finish, targetPos) > rules.hitRadius then
		return false, "ray misses rewound target"
	end
	return true, nil
end

return HitValidator
```

The history is a **ring buffer**: a fixed array of 64 samples with a moving head, so recording a sample never allocates or shifts anything. `positionAt` walks backwards from the newest sample until it finds one at or before the requested time, then interpolates towards the next newer one.

```luau
local Spec = require("./Spec")
local MovementValidator = require("./MovementValidator")
local HitValidator = require("./HitValidator")
local KeyedMutex = require("./KeyedMutex")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect
local V = vector.create

local config = { maxSpeed = 16, slack = 0.5, budgetMax = 12, budgetRegen = 4 }

describe("MovementValidator", function()
	it("accepts walking at full speed for a minute", function()
		local v = MovementValidator.new(config, V(0, 0, 0), 0)
		local t, x = 0, 0
		for _ = 1, 600 do
			t += 0.1 x += 1.6
			local verdict = v:check(V(x, 0, 0), t)
			expect(verdict).toBe("ok")
		end
	end)
	it("forgives one lag spike that teleports 10 studs", function()
		local v = MovementValidator.new(config, V(0, 0, 0), 0)
		expect((v:check(V(1.6, 0, 0), 0.1))).toBe("ok")
		expect((v:check(V(13.2, 0, 0), 0.2))).toBe("ok") -- 11.6 studs in 0.1 s
		expect((v:check(V(14.8, 0, 0), 0.3))).toBe("ok")
	end)
	it("corrects, then flags, a speed hack at double speed", function()
		local v = MovementValidator.new(config, V(0, 0, 0), 0)
		local verdicts = {}
		local x = 0
		for i = 1, 40 do
			x += 3.2
			local verdict, accepted = v:check(V(x, 0, 0), i * 0.1)
			verdicts[verdict] = (verdicts[verdict] or 0) + 1
			x = accepted.x -- a corrected client is put back
		end
		expect(verdicts.violation ~= nil).toBe(true)
	end)
	it("ignores vertical speed (falling)", function()
		local v = MovementValidator.new(config, V(0, 500, 0), 0)
		expect((v:check(V(0, 0, 0), 0.5))).toBe("ok")
	end)
end)

describe("HitValidator", function()
	local rules = { range = 300, hitRadius = 3, maxRewind = 0.4, shooterSlack = 6 }
	local function movingTarget()
		local h = HitValidator.newHistory()
		for i = 0, 60 do -- moves along +x at 20 studs/s, sampled at 60 Hz
			local t = i / 60
			HitValidator.record(h, t, V(20 * t, 0, 50))
		end
		return h
	end
	it("rewinds the target to the shot time", function()
		local h = movingTarget()
		local pos = HitValidator.positionAt(h, 0.5) :: vector
		expect(pos.x).toBeNear(10, 1e-4)
		local mid = HitValidator.positionAt(h, 0.5 + 1 / 120) :: vector
		expect(mid.x).toBeNear(10 + 20 / 120, 1e-4)
	end)
	it("accepts a shot aimed where the target was 300 ms ago", function()
		local h = movingTarget()
		local now, firedAt = 1.0, 0.7
		local targetThen = V(20 * firedAt, 0, 50)
		local dir = vector.normalize(targetThen - V(0, 0, 0))
		local ok = HitValidator.validate({ origin = V(0, 0, 0), direction = dir, firedAt = firedAt }, V(0, 0, 0), h, now, rules)
		expect(ok).toBe(true)
	end)
	it("refuses the same shot claimed as fired now", function()
		local h = movingTarget()
		local dir = vector.normalize(V(20 * 0.7, 0, 50))
		local ok, reason = HitValidator.validate({ origin = V(0, 0, 0), direction = dir, firedAt = 1.0 }, V(0, 0, 0), h, 1.0, rules)
		expect(ok).toBe(false)
		expect(reason).toBe("ray misses rewound target")
	end)
	it("refuses shots too old, from far away, or with a fake direction", function()
		local h = movingTarget()
		local dir = vector.normalize(V(10, 0, 50))
		expect(select(2, HitValidator.validate({ origin = V(0, 0, 0), direction = dir, firedAt = 0.2 }, V(0, 0, 0), h, 1, rules))).toBe("shot time out of window")
		expect(select(2, HitValidator.validate({ origin = V(0, 0, 30), direction = dir, firedAt = 0.9 }, V(0, 0, 0), h, 1, rules))).toBe("origin too far from shooter")
		expect(select(2, HitValidator.validate({ origin = V(0, 0, 0), direction = dir * 5, firedAt = 0.9 }, V(0, 0, 0), h, 1, rules))).toBe("direction not normalised")
	end)
end)

describe("KeyedMutex", function()
	it("serialises a check-yield-write sequence per key", function()
		local m = KeyedMutex.new(function(co) coroutine.resume(co) end)
		local coins = { alice = 100 }
		local paused = {}
		local function spend(amount)
			m:run("alice", function()
				local balance = coins.alice
				if balance < amount then return end
				table.insert(paused, coroutine.running())
				coroutine.yield() -- simulates a DataStore call in the middle
				coins.alice = balance - amount
			end)
		end
		local a = coroutine.create(spend)
		local b = coroutine.create(spend)
		coroutine.resume(a, 80) -- holds the lock, pauses mid-write
		coroutine.resume(b, 80) -- must wait for a
		expect(#paused).toBe(1)
		coroutine.resume(paused[1]) -- a finishes: 20 left; b now runs and sees 20
		expect(coins.alice).toBe(20)
		expect(#paused).toBe(1) -- b returned early: not enough coins
		expect(m:isHeld("alice")).toBe(false)
	end)
	it("releases the lock when the operation errors", function()
		local m = KeyedMutex.new(function(co) coroutine.resume(co) end)
		local ok, err = m:run("bob", function() error("boom", 0) end)
		expect(ok).toBe(false)
		expect(err).toBe("boom")
		expect(m:isHeld("bob")).toBe(false)
	end)
end)
Spec.run()
```

All ten tests in this file pass. The two hit tests show why rewinding matters: a target moving at 20 studs per second is hit by a shot aimed where it was 300 milliseconds ago, and the same shot claimed as fired "now" is correctly refused, because the target has since moved 6 studs.

The `maxRewind` limit is a deliberate trade-off. Rewinding further helps players on very slow connections, but also lets a player on a fast connection be shot after they reached cover, because the shooter's view of them is old. Most shooters cap rewind somewhere between 200 and 500 milliseconds and accept that players with worse connections must lead their targets.

What the validator cannot detect is an aimbot: a cheat that aims perfectly at real targets produces valid shots. Aimbots are caught statistically (Section 7.8), not by validating single shots.

### 7.6 Race conditions that duplicate items

The most expensive exploits are not speed hacks; they are duplication bugs, because duplicated items destroy an economy. Most come from the same shape of code:

```luau
--!strict
-- A duplication bug. Do not copy.
local function sellItem(player: Player, itemId: string)
	local inventory = getInventory(player)
	local item = inventory.items[itemId]
	if not item then
		return
	end
	local price = getPrice(item.defId) -- yields: reads a price from a data store
	addCoins(player, price)
	inventory.items[itemId] = nil
end
```

The function checks that the item exists, then **yields** while it reads a price, then removes the item. An exploiter fires the `Sell` remote twenty times in the same frame. All twenty calls pass the check before any of them reaches the removal, and the player is paid twenty times for one item.

The rule that prevents it: **for any one player (or any one item), check-and-act must not interleave.** Three ways to get there, best first:

1. **Do not yield between the check and the change.** Look up prices from data already in memory, and make the state change synchronously right after the check. Most cases can be written this way.
2. **Change first, then do the slow part, and undo on failure.** Remove the item, then pay; if paying fails, give the item back.
3. **Serialise per player** with a lock when a yield in the middle cannot be avoided.

A keyed mutex runs operations one at a time per key, letting others queue:

```luau
--!strict
-- KeyedMutex: runs async operations one at a time per key (for example per
-- player), so "check, yield, then write" can never interleave for that key.
-- `resume` defaults to task.spawn in Roblox; tests pass coroutine.resume.
-- Runs in any Luau.

local KeyedMutex = {}
KeyedMutex.__index = KeyedMutex

type Fields = { held: { [any]: { thread } }, resume: (thread) -> () }
export type KeyedMutex = setmetatable<Fields, typeof(KeyedMutex)>

function KeyedMutex.new(resume: ((thread) -> ())?): KeyedMutex
	return setmetatable({ held = {}, resume = resume or (task :: any).spawn }, KeyedMutex)
end

-- Runs fn while holding the lock for key. Yields while another holder runs.
-- Returns fn's success flag and result; never leaves the lock held on error.
function KeyedMutex.run<T>(self: KeyedMutex, key: any, fn: () -> T): (boolean, T | string)
	local queue = self.held[key]
	if queue then
		table.insert(queue, coroutine.running())
		coroutine.yield()
	else
		self.held[key] = {}
	end
	local ok, result = pcall(fn)
	local waiting = self.held[key]
	local nextThread = table.remove(waiting, 1)
	if nextThread then
		self.resume(nextThread) -- ownership passes straight to the next waiter
	else
		self.held[key] = nil
	end
	return ok, result
end

function KeyedMutex.isHeld(self: KeyedMutex, key: any): boolean
	return self.held[key] ~= nil
end

return KeyedMutex
```

The test in Section 7.5's file simulates exactly the double-spend: two purchases of 80 coins from a balance of 100, where the first pauses in the middle (as a DataStore call would). With the mutex, the second waits, sees 20 coins, and refuses. Without it, both would see 100 and both would succeed.

Two properties make it safe in practice: ownership of the lock passes directly to the next waiter, so a third request cannot slip in between, and an error inside the operation still releases the lock. In Rift Raiders, every inventory, wallet and trade operation runs inside `mutex:run(player.UserId, ...)`. Chapter 9 adds the other half: making the saved data itself impossible to duplicate across servers.

### 7.7 Keeping secrets on the server

The cheapest defence is not sending what a client should not know:

- **Loot crate contents** are rolled on the server when the crate is opened, not when it spawns. There is nothing to read in advance.
- **Hidden players and drones** beyond the interest radius (Chapter 6) are never replicated, so a wall-hack overlay has nothing to draw beyond it. Inside the radius, line-of-sight culling can hide players behind walls, at extra server cost.
- **Server-only modules** live in `ServerScriptService` or `ServerStorage`, which clients do not receive. Shared modules must contain nothing a cheater could use: no damage formulas with secret multipliers, no admin lists, no API keys.
- **Remote names do not need to be clever.** Obscuring names stops nobody; exploit tools list every remote. Validation is the defence.

### 7.8 Detecting and responding to cheating

Some cheats produce only valid-looking actions: aimbots, auto-farming scripts, macros. These are found statistically, by comparing a player's behaviour with the population:

| Signal | Honest players | Suspicious |
| --- | --- | --- |
| Headshot ratio over 200 shots | Rarely above 40 percent | Consistently above 70 percent |
| Time from target appearing to first hit | Usually over 200 ms | Repeatedly under 50 ms |
| Session length with continuous farming | Breaks, varied routes | 10 hours, identical routes |
| Corrections from movement validation | Rare, clustered with high ping | Frequent at low ping |

Turn signals into a **suspicion score** per player, logged with evidence (which signals, when, with what values). Then respond in proportion:

1. **Log only** while you tune thresholds against real data. Every detector has false positives; measure them first.
2. **Quiet handling**: matchmake high-suspicion players together, reduce their rewards, or require extra validation. This costs little if you are wrong.
3. **Ban** with clear evidence, using `Players:BanAsync`. Its configuration takes up to 50 `UserIds`, a `Duration` in seconds (`-1` for permanent), a `DisplayReason` shown to the player (up to 400 characters, filtered), a `PrivateReason` kept for your records (up to 1,000 characters, never sent to the client), and `ExcludeAltAccounts`, which defaults to `false`, so by default the ban also applies to accounts Roblox detects as the same person's alternates. `Players.BanningEnabled` must be on. `GetBanHistoryAsync` and `UnbanAsync` let moderators review and reverse bans.

```luau
--!strict
-- ServerScriptService/Server/Services/Moderation/Ban (Studio)
local Players = game:GetService("Players")

local function banForCheating(userId: number, evidence: string)
	local ok, err = pcall(function()
		Players:BanAsync({
			UserIds = { userId },
			Duration = 7 * 24 * 3600, -- one week for a first offence
			DisplayReason = "Banned for using cheats. You can appeal through our community server.",
			PrivateReason = evidence:sub(1, 1000),
			ExcludeAltAccounts = false,
			ApplyToUniverse = true,
		})
	end)
	if not ok then
		warn("ban failed for " .. userId .. ": " .. tostring(err))
	end
end

return banForCheating
```

Rift Raiders bans automatically only for violations that cannot happen honestly (a remote argument no client code ever sends, such as a negative trade quantity), and sends everything else to a human moderator's queue. A wrongly banned player is a lost player and, often, a public complaint.

### 7.9 Client-side anti-cheat

Client scripts that look for cheats (checking whether the character's walk speed was changed, whether unknown scripts exist) can catch careless cheaters, and some games use them as an early-warning signal. They cannot be trusted: everything on the client can be read and disabled. Treat a client anti-cheat report as one weak signal in the suspicion score, never as grounds for action by itself, and never put anything in it that would help an exploiter (such as a list of what you check server-side).

### 7.10 A security review for a large game

Before each release, Rift Raiders' team walks this list:

1. Every remote: is the payload checked with `Check` before use, and is the remote rate-limited?
2. Every state change triggered by a client: can two calls interleave across a yield? If so, is it under the player's mutex?
3. Every reward: is it granted on the server from server-side state, never from a client's claim of what it earned?
4. Every value sent to clients: does any client need it? Could it reveal hidden information?
5. Every new instance replicated: does it carry attributes that reveal secrets?
6. Every economy change: is it logged with enough detail to reverse it (Chapter 9's ledger)?
7. Every automatic punishment: can it trigger for an honest player? What is its measured false-positive rate?

### 7.11 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Checking movement with a hard speed limit | Players on poor connections are kicked | A tolerance budget; correct before punishing |
| Validating hits against current positions | Honest hits miss; the game feels broken | Rewind with a position history |
| Unlimited rewind | Players are shot after reaching cover | Cap rewind (Rift Raiders: 400 ms) |
| A yield between check and change | Duplication by firing a remote many times at once | No yield, change-then-undo, or a per-player mutex |
| `os.clock()` in simulation code under server authority | Logic breaks during resimulation | `time()` inside bound functions |
| Destroying instances inside `BindToSimulation` | Errors | Flag with an attribute; destroy in `PostSimulation` |
| Rolling loot when a crate spawns | Exploiters read contents in advance | Roll on open, on the server |
| Banning on a single heuristic | Honest players banned | Score, log, review; auto-ban only the impossible |

### Exercises

1. **Vertical check.** `MovementValidator` ignores vertical movement. Write a vertical rule that allows a player to rise at most a jump's height (plus slack) above the last ground the server saw them stand on, and always allows falling. Explain why "ground" must come from a server-side raycast. Test a jump, a fall from a cliff and a fly hack that rises 5 studs per check.
2. **Fire-rate limit with history.** Write `FireRateLimiter.new(minInterval)` with `allow(claimedTime, now)` that rejects shots closer together than `minInterval` by their claimed times, and rejects claimed times that go backwards. Explain why limiting by claimed time, not arrival time, is fairer for players on jittery connections, and what stops a cheater from claiming spaced-out times for shots fired together.
3. **Rewind with teleports.** If a target teleports (respawns) between two samples, interpolating between them puts it at a point halfway across the map it never visited. Add a `teleport` flag to `record` so `positionAt` never interpolates across a teleport. Test it.
4. **Find the race.** This craft function has a duplication bug: it checks that a player has 3 scrap, calls `InventoryService:addItem(player, "plating")` (which yields to log analytics), then removes 3 scrap. Describe how to exploit it and rewrite it two ways: without the race by reordering, and with `KeyedMutex`.
5. **Suspicion score.** Design a score from 0 to 100 combining headshot ratio, reaction time and movement corrections. Write it as a pure function with documented weights, and test that a strong player with 45 percent headshots and 180 ms reactions scores under 30, while 80 percent headshots and 40 ms reactions scores over 70.

## Chapter 8: Client prediction, interpolation and lag compensation

Chapter 7 showed that Roblox's server authority model predicts and rolls back for you. This chapter opens the box. You will build client prediction with server reconciliation from scratch, run it over a simulated network with latency, jitter and packet loss, measure what breaks and why, and then build the other half of networked movement: showing *other* entities smoothly with an interpolation buffer and a synchronised clock.

There are three reasons to learn this even though the engine can do it. You need it for systems the engine does not predict, such as a custom vehicle, a grappling hook or Rift Raiders' drones replicated through snapshots (Chapter 6). You need it to debug the engine's prediction when something snaps. And the ideas (sequence numbers, replay, interpolation delay) are the same in every networked game ever made.

### 8.1 The problem in one picture

With 100 milliseconds of latency each way, the round trip is 200 milliseconds:

```text
time (ms)    0          100          200
client       press W ----------------------> sees movement (no prediction)
server                  receives W, moves
                        sends new state ----------> arrives at 200
```

Without prediction, every key press takes 200 milliseconds to show, which feels like moving through syrup. With prediction, the client moves immediately and the server's state, when it arrives, should agree with what the client already showed. The work is in handling the times it does not agree.

### 8.2 Determinism and a fixed time step

Prediction only works if the client and server compute the same result from the same inputs. That requires:

- **A fixed time step.** Both sides advance the simulation in steps of exactly 1/60 second. A variable frame time (one step of 0.016, the next of 0.021) gives different results from the same inputs. A game loop accumulates real elapsed time and runs as many fixed steps as fit, carrying the remainder to the next frame. This is the same fixed-step loop described in *Game Programming Fundamentals*; under server authority, `BindToSimulation` provides it.
- **The same code.** One shared module, not a client version and a server version that drift apart.
- **Inputs, not results.** The client sends "stick pushed right, dash pressed", never "I am now at (14, 3, 7)".
- **Clamped inputs.** The server must clamp the input the same way the client does, or a client that sends a stick value of 100 moves 100 times faster on the server.

Rift Raiders' movement step for this chapter's experiments:

```luau
--!strict
-- Movement: deterministic character movement for prediction tests.
-- Same state + same input + same dt = same result, on client and server.
-- Runs in any Luau.

export type State = { pos: vector, vel: vector }
export type Input = { seq: number, moveX: number, moveZ: number, dash: boolean }

local Movement = {}

Movement.SPEED = 16
Movement.ACCEL = 120
Movement.DASH_SPEED = 60
Movement.DT = 1 / 60 -- fixed step

function Movement.step(s: State, input: Input, dt: number): State
	-- Clamp input: a client could send (100, 100). Length at most 1.
	local wish = vector.create(input.moveX, 0, input.moveZ)
	local len = vector.magnitude(wish)
	if len > 1 then
		wish /= len
	end
	local target = wish * Movement.SPEED
	local diff = target - s.vel
	local maxChange = Movement.ACCEL * dt
	local diffLen = vector.magnitude(diff)
	local vel = if diffLen > maxChange then s.vel + diff / diffLen * maxChange else target
	if input.dash and len > 0 then
		vel = wish * Movement.DASH_SPEED
	end
	return { pos = s.pos + vel * dt, vel = vel }
end

return Movement
```

The input's length is clamped to 1 before anything else, so a hacked client sending `(100, 0)` moves at normal speed; the test checks that two minutes of such input never exceeds `SPEED`.

### 8.3 Prediction and reconciliation

The client keeps every input it has sent but the server has not yet confirmed. Each input has a **sequence number**. The server, when it sends its state, says which input it processed last.

When an authoritative state arrives:

1. Drop every stored input with a sequence number at or below the one the server confirmed. Those are already part of the server's state.
2. Start from the server's state.
3. Replay every remaining input, in order, with the same step function.
4. The result is the new predicted state.

If nothing unexpected happened, the replay lands exactly where the client already was, and the player sees nothing. If something did (the server had to guess an input, or another player pushed you), the replay lands somewhere else and the client corrects.

```luau
--!strict
-- Prediction: client-side prediction with server reconciliation.
-- The client applies each input immediately and keeps it until the server
-- confirms it. When an authoritative state arrives, the client starts from it
-- and replays every input the server has not processed yet.
-- Runs in any Luau.
local Movement = require("./Movement")

local Prediction = {}
Prediction.__index = Prediction

type Fields = {
	state: Movement.State,
	pending: { Movement.Input },
	nextSeq: number,
	corrections: number,
	lastError: number,
}
export type Predictor = setmetatable<Fields, typeof(Prediction)>

function Prediction.new(start: Movement.State): Predictor
	return setmetatable({ state = start, pending = {}, nextSeq = 1, corrections = 0, lastError = 0 }, Prediction)
end

-- Called every fixed step with the local player's input. Returns the input
-- (with its sequence number) for sending to the server.
function Prediction.apply(self: Predictor, moveX: number, moveZ: number, dash: boolean): Movement.Input
	local input = { seq = self.nextSeq, moveX = moveX, moveZ = moveZ, dash = dash }
	self.nextSeq += 1
	self.state = Movement.step(self.state, input, Movement.DT)
	table.insert(self.pending, input)
	return input
end

-- Called when the server's state for "all inputs up to lastSeq" arrives.
function Prediction.reconcile(self: Predictor, serverState: Movement.State, lastSeq: number)
	-- Drop inputs the server has already applied.
	local keep = {}
	for _, input in self.pending do
		if input.seq > lastSeq then
			table.insert(keep, input)
		end
	end
	self.pending = keep
	-- Replay the rest on top of the authoritative state.
	local replayed = serverState
	for _, input in keep do
		replayed = Movement.step(replayed, input, Movement.DT)
	end
	local err = vector.magnitude(replayed.pos - self.state.pos)
	self.lastError = err
	if err > 0.01 then
		self.corrections += 1
	end
	self.state = replayed
end

return Prediction
```

### 8.4 An experiment over a bad network

To see prediction work, and fail, the book runs a client and a server against each other over simulated network links. `NetSim` delivers messages after a latency plus random jitter, and drops a fraction of them:

```luau
--!strict
-- NetSim: a one-way network link with latency, jitter and loss, for testing.
-- Runs in any Luau.
local Rng = require("./Rng")

local NetSim = {}
NetSim.__index = NetSim

type Fields = { queue: { { at: number, msg: any } }, latency: number, jitter: number, loss: number, rng: Rng.Rng }
export type Link = setmetatable<Fields, typeof(NetSim)>

function NetSim.new(latency: number, jitter: number, loss: number, seed: number): Link
	return setmetatable({ queue = {}, latency = latency, jitter = jitter, loss = loss, rng = Rng.new(seed) }, NetSim)
end

function NetSim.send(self: Link, now: number, msg: any)
	if self.rng:next() < self.loss then
		return
	end
	local at = now + self.latency + self.rng:next() * self.jitter
	table.insert(self.queue, { at = at, msg = msg })
end

-- Returns every message due by `now`, in arrival order (which may differ from send order).
function NetSim.receive(self: Link, now: number): { any }
	table.sort(self.queue, function(a, b)
		return a.at < b.at
	end)
	local out = {}
	while self.queue[1] and self.queue[1].at <= now do
		table.insert(out, table.remove(self.queue, 1).msg)
	end
	return out
end

return NetSim
```

The lab plays 20 seconds of zig-zag movement with a dash every three seconds, then 10 seconds standing still so both sides come to rest, and reports the gap between them:

```luau
--!strict
-- PredictionLab: runs a client and a server over simulated links for a
-- number of seconds and reports how well prediction held up.
-- Runs in any Luau.
local Movement = require("./Movement")
local Prediction = require("./Prediction")
local NetSim = require("./NetSim")

export type Options = {
	seconds: number,
	latency: number, -- one way, seconds
	jitter: number,
	loss: number,
	redundancy: number, -- inputs repeated per message
	adaptive: boolean?, -- if true, send every unacknowledged input, up to 10
	inputCap: number?, -- inputs the server may process per tick (default 3)
	reconcile: boolean,
	seed: number,
}

export type Result = {
	finalError: number, -- distance between client and server once both are at rest
	maxError: number, -- worst gap seen at any reconcile
	corrections: number,
	substituted: number, -- inputs the server never got and had to guess
}

local function scriptedInput(tick: number): (number, number, boolean)
	-- Zig-zag every second, dash every 3 seconds.
	local phase = (tick // 60) % 4
	local x = if phase == 0 then 1 elseif phase == 2 then -1 else 0
	local z = if phase == 1 then 1 elseif phase == 3 then -1 else 0.5
	return x, z, tick % 180 == 0
end

local function run(o: Options): Result
	local start = { pos = vector.zero, vel = vector.zero }
	local client = Prediction.new(start)
	local up = NetSim.new(o.latency, o.jitter, o.loss, o.seed)
	local down = NetSim.new(o.latency, o.jitter, o.loss, o.seed + 1)

	local server = { state = start, lastSeq = 0, received = {} :: { [number]: Movement.Input }, waited = 0, lastInput = nil :: Movement.Input? }
	local substituted, maxError = 0, 0
	local sentHistory: { Movement.Input } = {}
	local ticks = math.floor(o.seconds * 60)
	local dt = Movement.DT

	-- After the scripted part, the player stands still for 10 seconds while
	-- inputs keep flowing, so the server catches up and both sides come to rest.
	for tick = 1, ticks + 600 do
		local now = tick * dt
		-- Client: sample input, predict, send the last few inputs.
		do
			local x, z, dash = 0, 0, false
			if tick <= ticks then
				x, z, dash = scriptedInput(tick)
			end
			local input = client:apply(x, z, dash)
			table.insert(sentHistory, input)
			local packet = {}
			if o.adaptive then
				for i = math.max(1, #client.pending - 9), #client.pending do
					table.insert(packet, client.pending[i])
				end
			else
				for i = math.max(1, #sentHistory - o.redundancy + 1), #sentHistory do
					table.insert(packet, sentHistory[i])
				end
			end
			up:send(now, packet)
		end
		-- Server: take inputs in order; if one is missing while
		-- later ones wait for 2 ticks, guess it by repeating the previous input.
		for _, packet in up:receive(now) do
			for _, input in packet do
				if input.seq > server.lastSeq then
					server.received[input.seq] = input
				end
			end
		end
		local processed = 0
		while processed < (o.inputCap or 3) do -- a cap per tick: no fast-forward exploits
			local nextInput = server.received[server.lastSeq + 1]
			if nextInput == nil then
				local later = false
				for seq in server.received do
					if seq > server.lastSeq then
						later = true
						break
					end
				end
				if later and server.waited >= 2 and server.lastInput then
					local guess = table.clone(server.lastInput)
					guess.seq = server.lastSeq + 1
					guess.dash = false
					nextInput = guess
					substituted += 1
				else
					if later then
						server.waited += 1
					end
					break
				end
			end
			server.waited = 0
			server.received[server.lastSeq + 1] = nil
			server.state = Movement.step(server.state, nextInput, dt)
			server.lastSeq = nextInput.seq
			server.lastInput = nextInput
			processed += 1
		end
		-- Server sends its state 20 times a second.
		if tick % 3 == 0 then
			down:send(now, { state = server.state, lastSeq = server.lastSeq })
		end
		-- Client: reconcile with the newest authoritative state.
		local newest = nil
		for _, msg in down:receive(now) do
			if newest == nil or msg.lastSeq > newest.lastSeq then
				newest = msg
			end
		end
		if newest and o.reconcile then
			client:reconcile(newest.state, newest.lastSeq)
			maxError = math.max(maxError, client.lastError)
		end
	end
	return {
		finalError = vector.magnitude(client.state.pos - server.state.pos),
		maxError = maxError,
		corrections = client.corrections,
		substituted = substituted,
	}
end

return run
```

The server side models what real servers do:

- **Inputs are processed in order.** Inputs that arrive early wait in a table until the gap before them is filled.
- **A missing input is guessed after a short wait.** If input 41 is missing but 42 has arrived, the server waits two ticks, then assumes input 41 was the same as input 40 (without the dash: guessing a dash would be generous to cheaters). Waiting forever would freeze the player.
- **At most three inputs per tick.** A server that processed every queued input at once would let a client store up inputs and then "fast-forward", a classic speed exploit.
- **State goes out 20 times a second**, not 60.

The client sends each input once, or bundles the last few inputs into every message (**redundancy**), so one lost message does not lose the input.

```luau
local Spec = require("./Spec")
local Movement = require("./Movement")
local Interpolator = require("./Interpolator")
local ClockSync = require("./ClockSync")
local run = require("./PredictionLab")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect
local V = vector.create

describe("Movement", function()
	it("is deterministic and clamps oversized input", function()
		local s = { pos = vector.zero, vel = vector.zero }
		local a = Movement.step(s, { seq = 1, moveX = 1, moveZ = 0, dash = false }, 1 / 60)
		local b = Movement.step(s, { seq = 1, moveX = 1, moveZ = 0, dash = false }, 1 / 60)
		expect(a.pos == b.pos).toBe(true)
		local hacked = s
		for _ = 1, 120 do hacked = Movement.step(hacked, { seq = 1, moveX = 100, moveZ = 0, dash = false }, 1 / 60) end
		expect(vector.magnitude(hacked.vel)).toBeNear(Movement.SPEED, 1e-4)
	end)
end)

describe("Prediction over a bad network", function()
	local base = { seconds = 20, latency = 0.1, jitter = 0.03, seed = 3 }
	it("converges exactly on a clean link", function()
		local r = run({ seconds = base.seconds, latency = base.latency, jitter = base.jitter, loss = 0, redundancy = 3, reconcile = true, seed = base.seed })
		print(string.format("    clean: final %.4f, max %.4f, corrections %d", r.finalError, r.maxError, r.corrections))
		expect(r.finalError).toBeLessThan(1e-6)
		expect(r.corrections).toBe(0)
	end)
	it("stays converged with 10% loss thanks to redundancy", function()
		local r = run({ seconds = base.seconds, latency = base.latency, jitter = base.jitter, loss = 0.1, redundancy = 3, reconcile = true, seed = base.seed })
		print(string.format("    10%% loss, 3x redundancy: final %.4f, max %.4f, corrections %d, guessed %d", r.finalError, r.maxError, r.corrections, r.substituted))
		expect(r.finalError).toBeLessThan(1e-6)
	end)
	it("needs reconciliation when the server has to guess inputs", function()
		local opts = { seconds = base.seconds, latency = base.latency, jitter = base.jitter, loss = 0.3, redundancy = 1, reconcile = true, seed = base.seed }
		local withR = run(opts)
		opts.reconcile = false
		local without = run(opts)
		print(string.format("    30%% loss, no redundancy: with reconcile final %.3f, max %.3f, corrections %d (guessed %d); without %.3f", withR.finalError, withR.maxError, withR.corrections, withR.substituted, without.finalError))
		expect(withR.substituted).toBeGreaterThan(0)
		expect(withR.finalError).toBeLessThan(1e-6)
		expect(without.finalError).toBeGreaterThan(1)
	end)
end)

describe("Interpolator", function()
	it("blends between snapshots at the delayed render time", function()
		local interp = Interpolator.new(0.1)
		interp:push(1.00, V(0, 0, 0))
		interp:push(1.05, V(5, 0, 0))
		interp:push(1.10, V(10, 0, 0))
		expect((interp:sample(1.175) :: vector).x).toBeNear(7.5, 1e-4) -- renders t = 1.075
	end)
	it("ignores late duplicates and extrapolates only briefly", function()
		local interp = Interpolator.new(0.1, 0.1)
		interp:push(1.0, V(0, 0, 0))
		interp:push(1.1, V(10, 0, 0))
		interp:push(1.05, V(999, 0, 0)) -- arrived late: ignored
		expect((interp:sample(1.25) :: vector).x).toBeNear(15, 1e-4) -- 0.05 s ahead at 100 studs/s
		expect((interp:sample(2.0) :: vector).x).toBeNear(20, 1e-4) -- capped at 0.1 s ahead
	end)
end)

describe("ClockSync", function()
	it("recovers the offset despite noisy round trips", function()
		local sync = ClockSync.new(16)
		local trueOffset = 1000.25
		local rtts = { 0.12, 0.5, 0.11, 0.3, 0.9, 0.13, 0.4, 0.12, 0.6, 0.11, 0.2, 0.7 }
		local t = 0
		for _, rtt in rtts do
			-- Queues delay the reply leg on slow samples, which biases them.
			local outLeg = 0.05
			local serverTime = t + outLeg + trueOffset
			sync:addSample(t, serverTime, t + rtt)
			t += 1
		end
		expect(sync:offset()).toBeNear(trueOffset, 0.02)
	end)
end)
Spec.run()
```

The results, with 100 ms latency each way and up to 30 ms jitter:

| Scenario | Inputs the server had to guess | Client corrections | Largest correction | Gap at rest |
| --- | --- | --- | --- | --- |
| No loss, 3 inputs per message | 0 | 0 | 0 studs | 0 |
| 10% loss, 3 inputs per message | 1 | 0 | 0 studs | 0 |
| 30% loss, 1 input per message, with reconciliation | 533 | 8 | 9.2 studs | 0 |
| 30% loss, 1 input per message, no reconciliation | 533 | n/a | n/a | 9.9 studs |

What the table teaches:

- **Redundancy nearly eliminates guessing.** At 10 percent loss, sending the last three inputs in every message meant only one input in 1,800 was ever lost entirely. That costs a few bytes per message and is always worth it.
- **Most guesses are right.** At 30 percent loss with no redundancy, the server guessed 533 inputs, but only 8 produced a visible correction, because a player's input usually does not change from one sixtieth of a second to the next.
- **The bad corrections are dashes.** The largest correction, 9.2 studs, is a dash the server never received and guessed as "no dash". The client had dashed, the server had not, and reconciliation snapped the client back. Players experience this as rubber-banding.
- **Without reconciliation, client and server drift apart for good.** The client ends 9.9 studs from where the server thinks it is, and every later interaction (shots, pickups) happens at the wrong place.

### 8.5 Hiding corrections

A correction of a few centimetres can be applied instantly. A larger one looks like a teleport. Two techniques make corrections gentle:

- **Smooth the visual, not the state.** Keep the corrected state as the truth for simulation, but draw the character at an offset that decays to zero over 100 to 200 milliseconds. The player sees a quick slide rather than a snap.
- **Snap when it is large.** Past a threshold (Rift Raiders uses 4 studs), smoothing looks worse than snapping, because the player watches their character slide through a wall. Snap, and play a small effect so it reads as intentional.

Server authority's own prediction applies corrections for you; the same advice applies to effects you draw on top, such as a camera that follows the character. Smooth the camera, and the character's corrections become far less noticeable.

### 8.6 Other entities: interpolation

Prediction is for the things the local player controls. Everything else (other players, drones) cannot be predicted, because the client does not know their inputs. Instead, the client shows them **slightly in the past**, blending between snapshots it has already received:

```text
snapshots arrive   t=1.00     t=1.05     t=1.10  (server times)
render time = now - 100 ms; if now = 1.175, render t = 1.075:
                    halfway between the 1.05 and 1.10 snapshots
```

The delay must cover one snapshot interval (50 ms at 20 per second), plus jitter, plus a lost snapshot now and then. Rift Raiders uses 100 milliseconds. Shorter delays make drones more current but stutter when a snapshot is late; longer ones are smoother and more out of date.

```luau
--!strict
-- Interpolator: shows remote entities slightly in the past, blending between
-- the two snapshots around the render time, so movement is smooth even
-- though snapshots arrive 20 times a second, late and unevenly.
-- Runs in any Luau.

local Interpolator = {}
Interpolator.__index = Interpolator

type Sample = { t: number, pos: vector }
type Fields = { samples: { Sample }, delay: number, maxExtrapolate: number }
export type Interpolator = setmetatable<Fields, typeof(Interpolator)>

-- delay: how far behind the newest data to render (seconds), typically
-- two snapshot intervals plus a little jitter allowance.
function Interpolator.new(delay: number, maxExtrapolate: number?): Interpolator
	return setmetatable({ samples = {}, delay = delay, maxExtrapolate = maxExtrapolate or 0.1 }, Interpolator)
end

-- serverTime is the time the snapshot describes, on the server's clock.
function Interpolator.push(self: Interpolator, serverTime: number, pos: vector)
	local samples = self.samples
	local n = #samples
	if n > 0 and serverTime <= samples[n].t then
		return -- out of order or duplicate (unreliable delivery): ignore
	end
	table.insert(samples, { t = serverTime, pos = pos })
	if #samples > 32 then
		table.remove(samples, 1)
	end
end

-- Position to draw at the given estimated server time.
function Interpolator.sample(self: Interpolator, serverNow: number): vector?
	local samples = self.samples
	local n = #samples
	if n == 0 then
		return nil
	end
	local t = serverNow - self.delay
	if t <= samples[1].t then
		return samples[1].pos
	end
	for i = n, 2, -1 do
		local a, b = samples[i - 1], samples[i]
		if a.t <= t and t <= b.t then
			local alpha = (t - a.t) / (b.t - a.t)
			return a.pos + (b.pos - a.pos) * alpha
		end
	end
	-- Past the newest sample: extrapolate a little along the last velocity,
	-- then hold, rather than guessing for long.
	local last = samples[n]
	if n >= 2 then
		local prev = samples[n - 1]
		local ahead = math.min(t - last.t, self.maxExtrapolate)
		local vel = (last.pos - prev.pos) / (last.t - prev.t)
		return last.pos + vel * ahead
	end
	return last.pos
end

return Interpolator
```

When no newer snapshot has arrived (a burst of loss), the interpolator **extrapolates**: it continues along the last velocity, but only for a short time (0.1 seconds by default), then holds still. Extrapolating for longer produces drones that fly through walls and then snap back when the truth arrives.

Interpolation is also why the lag compensation in Chapter 7 is needed: what a player shoots at is where the target was about 100 milliseconds plus half the round trip ago.

### 8.7 Knowing the server's time

Interpolation needs to know "server time now" on the client. The client's clock and the server's clock are unrelated, so the client estimates the offset between them, as NTP (the internet's time protocol) does:

1. The client sends a ping stamped with its own time, `sentAt`.
2. The server answers with its time, `serverTime`.
3. The client receives it at `receivedAt`. The round trip is `receivedAt - sentAt`. Assuming the reply took half of it, the server's clock read `serverTime + rtt / 2` at `receivedAt`, so the offset is that minus `receivedAt`.

Round trips vary, and a slow sample usually means the message waited in a queue on one leg, which biases its estimate. So keep recent samples and trust the ones with the shortest round trips:

```luau
--!strict
-- ClockSync: estimates the offset between this client's clock and the
-- server's from ping samples, trusting the samples with the lowest round
-- trip (they were least delayed by queues).
-- Runs in any Luau.

local ClockSync = {}
ClockSync.__index = ClockSync

type Sample = { rtt: number, offset: number }
type Fields = { samples: { Sample }, keep: number }
export type ClockSync = setmetatable<Fields, typeof(ClockSync)>

function ClockSync.new(keep: number?): ClockSync
	return setmetatable({ samples = {}, keep = keep or 16 }, ClockSync)
end

-- sentAt and receivedAt are client clock times; serverTime is the server's
-- clock when it answered the ping.
function ClockSync.addSample(self: ClockSync, sentAt: number, serverTime: number, receivedAt: number)
	local rtt = receivedAt - sentAt
	-- Assume the reply took half the round trip to come back.
	local offset = serverTime + rtt / 2 - receivedAt
	table.insert(self.samples, { rtt = rtt, offset = offset })
	if #self.samples > self.keep then
		table.remove(self.samples, 1)
	end
end

-- Median offset of the fastest third of recent samples.
function ClockSync.offset(self: ClockSync): number?
	local n = #self.samples
	if n == 0 then
		return nil
	end
	local sorted = table.clone(self.samples)
	table.sort(sorted, function(a, b)
		return a.rtt < b.rtt
	end)
	local best = {}
	for i = 1, math.max(1, n // 3) do
		table.insert(best, sorted[i].offset)
	end
	table.sort(best)
	return best[(#best + 1) // 2]
end

function ClockSync.serverNow(self: ClockSync, clientNow: number): number?
	local o = self:offset()
	return if o then clientNow + o else nil
end

return ClockSync
```

The test feeds samples whose slow round trips are deliberately biased and recovers the true offset to within 20 milliseconds.

In Roblox, `workspace:GetServerTimeNow()` gives a synchronised server time estimate on the client already, and under server authority `time()` inside the simulation is synchronised for you. Use them where they fit. A clock of your own is useful when you need to know its quality (the spread of round trips tells you how much to trust it) or when you are building something the engine does not cover.

### 8.8 Putting it together for drones

Rift Raiders' client-side drone pipeline, from Chapter 6's snapshots to the screen:

1. A snapshot arrives with its sequence number and the server time it describes.
2. `Snapshot.decode` produces the full state for that time.
3. For each drone in it, `interpolators[netId]:push(serverTime, position)`; new drones get a new interpolator and a model from a pool, and removed drones return their model to the pool after a short fade.
4. Every frame, in a `PreRender` handler, compute `renderTime = clockSync:serverNow(os.clock())` and move each drone's model to `interpolators[netId]:sample(renderTime)` with one `BulkMoveTo` call.

```luau
--!strict
-- StarterPlayerScripts/Client/Controllers/DroneView (Studio)
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Interpolator = require(ReplicatedStorage.Shared.Net.Interpolator)

local interpolators: { [number]: Interpolator.Interpolator } = {}
local models: { [number]: Model } = {}

local DroneView = {}

function DroneView.onSnapshot(serverTime: number, state: { [number]: { x: number, y: number, z: number } })
	for netId, s in state do
		local interp = interpolators[netId]
		if not interp then
			interp = Interpolator.new(0.1)
			interpolators[netId] = interp
		end
		interp:push(serverTime, vector.create(s.x, s.y, s.z))
	end
	for netId in interpolators do
		if state[netId] == nil then
			interpolators[netId] = nil -- removed from the snapshot; DronePool reclaims the model
		end
	end
end

RunService.PreRender:Connect(function()
	local serverNow = workspace:GetServerTimeNow()
	local parts, cframes = {}, {}
	for netId, interp in interpolators do
		local model = models[netId]
		local pos = interp:sample(serverNow)
		if model and model.PrimaryPart and pos then
			table.insert(parts, model.PrimaryPart)
			table.insert(cframes, CFrame.new(pos))
		end
	end
	workspace:BulkMoveTo(parts, cframes, Enum.BulkMoveMode.FireCFrameChanged)
end)

return DroneView
```

This listing uses `workspace:GetServerTimeNow()` for the render clock, as Section 8.7 suggests. The snapshot's `serverTime` must be on the same clock: the server stamps each snapshot with its own `workspace:GetServerTimeNow()` when it builds it.

### 8.9 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Variable time steps in predicted code | Client and server disagree on every frame | Fixed steps (or `BindToSimulation`) |
| Sending positions instead of inputs | Clients decide where they are; prediction becomes trust | Inputs only, simulated on the server |
| Not clamping inputs on the server | Oversized inputs move faster | Clamp in the shared step function |
| Processing all queued inputs at once | Clients store up inputs and fast-forward | A per-tick cap on processed inputs |
| One input per message on lossy links | Lost inputs become guesses and corrections | Repeat the last few inputs in every message |
| Snapping every correction | Constant jitter on poor connections | Smooth small corrections visually; snap large ones |
| Long extrapolation | Entities overshoot through walls, then snap | Extrapolate briefly, then hold |
| Mixing clocks | Interpolation jumps or freezes | One server-time clock for stamps and rendering |

### Exercises

1. **Adaptive redundancy.** Change the lab so the client repeats every unacknowledged input, up to 10, instead of a fixed number. Run the 30 percent loss scenario and report guesses and corrections. What does this cost in bandwidth, in inputs per message, at 200 ms round trip?
2. **Visual smoothing.** Write `Smoother.new(decaySeconds, snapDistance)` with `correct(oldPos, newPos)` and `offset(dt)` so that a correction of under `snapDistance` is drawn as an offset decaying to zero over `decaySeconds`, and a larger one snaps. Test both.
3. **Interpolation delay.** Using `NetSim` with 50 ms jitter and 5 percent loss, push snapshots at 20 per second into interpolators with delays of 50, 100 and 150 ms, and count frames (at 60 per second) where the interpolator had to extrapolate. Which delay would you ship?
4. **Speed exploit.** Remove the "at most three inputs per tick" cap from the lab and write a client that sends nothing for one second, then all 60 inputs at once. Show what happens to its position on the server, and why the cap fixes it.
5. **Clock drift.** Real clocks drift: a client's clock may run 0.01 percent fast. Extend the `ClockSync` test so the client's clock drifts and samples continue for 10 minutes. Does keeping only the last 16 samples handle it? Explain.

## Chapter 9: Data at scale: session locking, schemas and trades that never duplicate

Players forgive bugs. They do not forgive lost items, and an economy does not survive duplicated ones. Chapter 15 of the first book built a profile service with `UpdateAsync`, versioned schemas and an outline of session locking. This chapter builds the full machinery Rift Raiders relies on: a session-locked profile store that survives errors, crashes and frozen servers, a migration system that can upgrade any old save, items with unique identities, and a trade protocol that leaves both players with exactly the right items no matter which step a server crashes at. Every piece is tested against a fake data store with real `UpdateAsync` semantics, including crash tests at every step of a trade.

### 9.1 What can go wrong with saved data

The failures you must design for, roughly in order of how often they happen:

1. **A request fails.** Data store calls fail with throttling (codes 301 to 306 when a request queue is full), internal errors (501, 503, 504) and rejections (502). Retry with backoff.
2. **A request fails after it succeeded.** A timed-out write may have been committed anyway. Roblox's documentation says it plainly: a failed write does not guarantee the write did not happen. Design every write to be safe to repeat.
3. **Two servers write the same key.** A player leaves server A and joins server B before A has finished saving. B loads old data, A saves, B saves over A. The player loses everything they earned in their last minutes on A, or, in the worse variant, keeps items they sold on A.
4. **A server freezes or crashes.** It stops mid-way through something, and nothing it held in memory is ever saved.
5. **Old code meets new data.** During a rolling update, a server running last week's code loads a profile that this week's code already upgraded, and saves it back in the old shape.
6. **Multi-step operations stop half-way.** A trade has written one player's profile and not the other's.

Each one has a known fix. Together they make the rest of this chapter.

### 9.2 Limits that shape the design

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

### 9.3 Retrying correctly

Every call goes through a retry with exponential backoff: try, and on failure wait 1 second, then 2, then 4, then give up and report. Two rules make retries safe:

- **The operation must be safe to repeat.** `UpdateAsync` with a callback that computes the new value from the old one is safe if the callback is idempotent: running it twice gives the same result as once. "Set coins to 300" is idempotent; "add 50 coins" is not, unless the callback also records that this particular grant was applied.
- **Retries have a deadline.** A player waiting to join should not wait a minute; after three attempts, tell them their data could not be loaded and let them rejoin, rather than letting them play with a blank profile that will overwrite their real one.

### 9.4 A fake data store for tests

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

### 9.5 Session locking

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

### 9.6 Schemas and migrations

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

### 9.7 Items with identities

Shard Rush stored inventory as counts: `{ shards = 120 }`. Rift Raiders has items that differ (a rifle with rolled stats, a cape with a serial number), and items that can be traded. Each such item gets a **unique id** when it is created, on the server, with `HttpService:GenerateGUID(false)`:

```text
items = {
  ["3f1c9a4e-..."] = "pulse_rifle",
  ["8b20d7c1-..."] = "founders_cape",
}
```

Identity is what makes duplication detectable. If two inventories ever contain the same id, something duplicated it, and an audit job (Section 9.11) can find it, know which item is the copy, and see from the trade ledger how it happened. Stackable materials (scrap metal) stay as counts, because they are interchangeable and never traded one by one.

### 9.8 Trades that cannot duplicate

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

#### Walkthrough: why every crash point is safe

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

### 9.9 Wiring it into the game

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

### 9.10 Personal data, versions and rollbacks

Three more tools from the data store API matter at scale:

- **User ids on writes.** `UpdateAsync` and `SetAsync` can associate the keys you write with user ids (the callback's second return value, or `DataStoreSetOptions`). Associate each profile key with its player's user id. When Roblox forwards a right-to-erasure request for a user, you then know exactly which keys hold their data and can remove them, which privacy law requires. Handle these requests promptly, and remove the user from analytics exports too.
- **Versions.** The first write to a key in each UTC hour creates a backup version, kept for 30 days after it is overwritten. `ListVersionsAsync` lists a key's versions and `GetVersionAsync` reads one. That is your undo for a single player: if a bug wiped someone's inventory, you can find the version from before the bug and restore it (through the profile store, with the lock rules, so you do not overwrite a live session).
- **Listing keys.** `ListKeysAsync` with a prefix lists keys, which audit and migration jobs use. Listing has a low budget (5 + 2 per player per minute per server), so run such jobs slowly, from a dedicated server or through Open Cloud, never from gameplay code.

Rollback after a game-wide bug (a broken migration that corrupted every profile it touched) needs a plan before it happens. Rift Raiders logs the schema version and server version on every save, so it can find every affected key, and has a tested script that restores each one from the last version before the bad release.

### 9.11 An economy audit log

Every change to a player's items or currency is recorded in a compact log: who, what, how much, why (`craft`, `trade:t-8c1...`, `purchase:receipt-...`) and when. The log goes to an external analytics store through `HttpService`, or into an `AnalyticsService` economy event (Chapter 16), not into the profile itself, which would grow without limit.

The log makes three jobs possible: answering a support ticket ("where did my rifle go?"), detecting duplication (the same item id appearing in two inventories, or currency appearing with no source), and measuring the economy (Chapter 16). When a duplication bug is found, the log is how you find every copy it made.

### 9.12 Common mistakes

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

### Exercises

1. **Idempotent grants.** Write `grantOnce(profileData, grantId, coins)` that adds coins only if `grantId` has not been applied, recording it in a `grants` table. Use it with `FakeDataStore.failAfterWrite` to show that a retried grant after a "failed but succeeded" write adds the coins once.
2. **A migration with a test.** Rift Raiders' version 4 renames `coins` to `credits` and moves item rarity into each item (`items[id] = { def = defId, rarity = "rare" }`, looking rarity up from a catalogue passed to the step). Write the step and a test that runs a version-1 profile through all four steps.
3. **Lock refresh.** `ProfileStore` refreshes the lock only when saving. Explain what happens if autosave is disabled and a player stays for 45 minutes, then write a test that shows it with the fake clock.
4. **Two trades at once.** Alice offers her rifle to Bob and, at the same moment, to Carol, in two trades that both reach `execute`. Show, with a test, which one succeeds and why the other fails.
5. **Duplicate detector.** Write `findDuplicates(profiles)` that takes a list of `{ key, items }` and returns every item id that appears in more than one profile, with the keys that hold it. Make it run in time proportional to the total number of items.

## Chapter 10: Cross-server systems: matchmaking, parties and shared state

A Roblox game is not one server; it is thousands of independent servers that know nothing about each other unless you connect them. Squads that queue together from different lobby servers, a matchmaker that fills rifts with players of similar skill, a party invitation sent to a friend on another server, a global event counter: all of these need state shared between servers. Chapter 16 of the first book introduced `MessagingService` and `MemoryStoreService` for a live leaderboard. This chapter uses them for real distributed systems, with the failure modes that come with them: lost messages, duplicate deliveries, servers that vanish mid-task, and shared budgets.

### 10.1 The tools and their guarantees

| Tool | Good for | Guarantees | Limits (December 2026) |
| --- | --- | --- | --- |
| `MessagingService` | Notifications between servers: invites, announcements, "squad assigned" | Best effort only: messages can be lost; usually arrive in 1 to 2 seconds | 1 KB per message; 600 + 240 per player sent per server per minute; 20 + 8 per player subscriptions per server |
| `MemoryStoreService` | Fast shared state that may expire: queues, tickets, leases, counters | Consistent per key; data expires (at most 45 days) | Request units: 1,000 + 120 per concurrent user per minute per experience; memory: 64 KB + 1.2 KB per user; 32 KB per value |
| `DataStoreService` | Durable state: profiles, trade records | Durable, consistent per key | Chapter 9 |
| `TeleportService` | Moving players between servers and places | Can fail; must be retried | Teleports per player are rate limited |

The design principle: **use messages to wake things up, and memory stores to hold the truth.** If a message is lost, the receiver must still find out eventually by reading the memory store. A system that only works when every message arrives does not work.

### 10.2 Memory store structures

`MemoryStoreService` offers three structures:

- **Sorted maps** (`GetSortedMap`) keep items ordered by key, or by an optional sort key, and support range reads with `GetRangeAsync`. Rift Raiders keeps the matchmaking queue in one, sorted by queue time.
- **Queues** (`GetQueue`) hand items out first in, first out. `ReadAsync` returns items and an id; the reader must `RemoveAsync` them with that id once processed, or they become visible again after a timeout. That makes queues safe against a reader crashing mid-task.
- **Hash maps** (`GetHashMap`) store values by key, spread across partitions, and can be scanned with `ListItemsAsync`. Keys are up to 128 characters and values up to 32 KB. Rift Raiders uses one for squads, assignments and leases.

All three cost **request units**. Reads that return several items cost one unit per item, a hash map `UpdateAsync` costs at least two, and scanning a hash map costs one per partition scanned plus one per item. A single sorted map or queue lives on one partition, which handles roughly 30,000 units a minute; a hash map key handles about 5,000 writes and 15,000 reads a minute. Hot data must be **sharded**: split across several structures or keys, for example one matchmaking queue per region and skill band rather than one global queue.

Every call can fail and should be retried with backoff, exactly like data stores.

### 10.3 Matchmaking design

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

### 10.4 One matchmaker at a time: leases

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

### 10.5 Reliable notifications over an unreliable channel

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

### 10.6 Walkthrough: the matchmaker service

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

### 10.7 Parties across servers

A squad forms in the lobby. If Alice is on lobby server 1 and invites her friend Bob on lobby server 7:

1. Alice's server writes the squad to the hash map: `squad:<id>` with members and leader, expiring after 10 minutes, refreshed while the squad exists.
2. It publishes an invite envelope on a topic Bob's server listens to. Rift Raiders uses one topic per lobby **shard** (`invites_<n>`, with `n = userId % 16`), because subscriptions per server are limited and one topic for every invite in the game would exceed the per-topic receive limit.
3. Bob's server receives it, checks Bob is still there, and shows the invite.
4. If Bob accepts, his server adds him to `squad:<id>` with `UpdateAsync` (refusing if the squad is full) and teleports him to Alice's lobby server, which holds the squad together.

Every step tolerates loss: if the invite message is lost, Alice can resend it; if Bob's acceptance races with someone else's, `UpdateAsync` decides who got the last slot.

### 10.8 Shared counters and global events

A community event ("destroy 10 million drones this weekend") needs a global counter. Writing to one key from every server would exceed that key's write limit. **Shard the counter**: each server adds its local count to one of 32 keys (`kills:0` to `kills:31`, chosen at random) once every 30 seconds, and the total is the sum of the 32. A reader sums them every minute and publishes the total. The counter is approximate while the weekend runs and exact once every server has flushed, which is all a progress bar needs. At the end, the final total is written to a data store, because memory store data expires.

### 10.9 Budgets and failure

Cross-server systems fail in ways single servers do not. Rift Raiders plans for each:

- **Request-unit budget exceeded**: calls fail with a throttling error. Back off, and reduce polling frequency under load. The matchmaker reads 200 tickets every 2 seconds at most: 6,000 units a minute, comfortably inside the budget at any player count where matchmaking is busy.
- **Memory quota exceeded**: writes fail. Keep values small, use short expirations, remove processed items explicitly instead of waiting for expiry.
- **The matchmaker server shuts down**: its lease expires in 15 seconds and another server takes over. Tickets are untouched, so nobody loses their place.
- **A reserved server never fills**: players whose teleport failed are put back in the queue by their lobby; the reserved rift server closes itself if nobody arrives within two minutes.
- **A region goes quiet**: the widening spread and partial rifts keep waits bounded.

### 10.10 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Treating `MessagingService` as reliable | Lost invites and assignments strand players | Messages wake things up; memory stores hold the truth; poll as a fallback |
| No dedupe on receivers | Duplicate deliveries double-apply actions | Envelopes with ids; idempotent handlers |
| One hot key or one global queue | Per-partition or per-key limits throttle the whole game | Shard by region, band or hash |
| Several servers running the matchmaker | Squads assigned twice | A lease, plus "assign only if unassigned" writes |
| Tickets without expiration | A crashed lobby leaves ghost squads in the queue | Short expiration, refreshed while waiting |
| Unbounded skill matching | Top players wait forever | Widen the spread with waiting time |
| Large message payloads | Over 1 KB is refused | Send ids; read data from the memory store |

### Exercises

1. **Skill bands.** Rift Raiders' queue becomes hot in Europe at peak. Shard each region's queue into five skill bands and write `bandFor(skill)`. Explain how the matchmaker should handle a squad near a band boundary, and how widening the spread interacts with bands.
2. **Fairness test.** Write a test that runs `Matchmaker.form` every 2 simulated seconds for 10 minutes while squads arrive at random (about one every 3 seconds, skill 800 to 2,600), and report the longest wait. Find the smallest `spreadPerSecond` that keeps every wait under 90 seconds.
3. **Queue reader safety.** A `MemoryStoreQueue` item read with `ReadAsync` becomes visible again if not removed before its invisibility timeout. Describe what happens if the matchmaker crashes after reserving a server but before removing the tickets, and which write in Section 10.6 stops a squad being assigned twice.
4. **Sharded counter.** Write a pure `ShardedCounter` with `add(n)` (local), `flush(map, rng)` (adds the local total to a random shard key in a `FakeMemoryStore`) and `read(map)` (sums the shards). Test that 50 simulated servers adding random amounts produce the exact total after all flush.
5. **Invite expiry.** Invites should expire after 60 seconds, even if the receiving server never hears that the squad filled up. Design the data (what is stored where, with which expiration) and the check Bob's server does when he clicks Accept.

## Chapter 11: Performance and the MicroProfiler

A game that runs at 60 frames per second on a developer's PC can run at 20 on the phone most players own. Chapter 18 of the first book set out the basics: measure first, set budgets, use streaming, fix leaks. This chapter goes further: reading the MicroProfiler to find exactly which code costs what, profiling the server as well as the client, knowing what Luau operations really cost (with measurements, including two popular myths they disprove), spreading big jobs across frames, and keeping memory flat over a three-hour session.

### 11.1 Budgets, per frame and per device

At 60 frames per second a frame lasts 16.7 milliseconds. Roblox's engine needs most of it for rendering, physics, animation and networking, so your scripts get a share, not the whole frame. Rift Raiders sets explicit script budgets, measured on its lowest supported device (a four-year-old mid-range phone):

| Work | Budget per frame (client) | Budget per frame (server) |
| --- | --- | --- |
| All game scripts together | 4 ms | 8 ms |
| ECS systems (Chapter 5) | 1.5 ms | 3 ms |
| UI updates | 1 ms | n/a |
| Networking encode and decode | 0.5 ms | 2 ms |
| Background jobs (time-sliced, Section 11.6) | 1 ms | 2 ms |

The server runs at a fixed 60 steps per second regardless of player devices, and every player on it suffers if it falls behind, so its budget is about total work for all players, not one.

### 11.2 Reading the MicroProfiler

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

#### Walkthrough: finding a spike

Rift Raiders' players reported a stutter every few seconds in busy rifts.

1. Open the MicroProfiler during a busy moment. Every 3 seconds or so one frame takes 40 ms instead of 14.
2. Pause on a tall frame. Under `Heartbeat`, one bar labelled `LootSystem` is 25 ms wide.
3. Inside it, many thin `Raycast` bars. The loot system raycasts from every dropped item to the ground every time a new drone dies, to settle items onto terrain.
4. The fix: raycast only for the newly dropped items, once, and time-slice the work (Section 11.6). The frame drops back to 14 ms.

The lesson is general: **spikes matter more than averages.** A steady 12 ms frame feels smooth; 10 ms frames with an occasional 40 ms one feel broken.

### 11.3 Profiling the server

Server performance problems are invisible in a client's MicroProfiler. Two ways in:

- **The Developer Console** (F9 in a live server, as a developer of the experience) has server tabs, including server memory and script activity, and can capture a server MicroProfiler recording for you to download and open.
- **Studio's Script Profiler** samples which functions are running and builds a report of where time goes, for the client or a test server. It is less precise about frames than the MicroProfiler, but good at answering "which function is hot overall".

On the server, watch the **heartbeat rate**. A server that cannot finish its frame in time runs fewer than 60 heartbeats per second, and physics, replication and every script slow down for all players. Rift Raiders logs its heartbeat rate every minute along with player and drone counts, so the team can see exactly which content breaks the budget.

### 11.4 What Luau operations cost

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

### 11.5 Garbage and memory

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

### 11.6 Spreading work across frames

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

### 11.7 Streaming and instance counts

With `StreamingEnabled`, clients hold only the parts of the world near them, which limits memory and the cost of every engine system that walks instances. Rift Raiders' rules:

- **Set models' `ModelStreamingMode` deliberately.** `Atomic` streams a model in and out as one piece, which suits drones and props that make no sense half-loaded. `Persistent` keeps a model on every client always, which suits small, important things like extraction beacons; use it sparingly, because persistent models never free their memory.
- **Never assume an instance exists on the client.** Use `WaitForChild` with a timeout, or react to `ChildAdded`, for anything inside the streamed world.
- **Count instances.** Each instance costs memory and time in rendering, physics and replication. A crate built from 200 parts costs far more than the same crate as one mesh. Rift Raiders' art budget per rift is 30,000 instances, checked by a test that counts the generated map (Chapter 14).

### 11.8 Rendering costs you control

Rendering is mostly the engine's work, but content decides its cost:

| Cost | What drives it | Rift Raiders' rule |
| --- | --- | --- |
| Draw calls | Distinct meshes and materials on screen | Reuse meshes; use a small set of materials and texture atlases |
| Triangles | Mesh detail | Levels of detail on large meshes; simple collision geometry |
| Transparency and overdraw | Layers of transparent surfaces and particles | Cap particle rates; avoid stacked transparent parts |
| Shadows and lights | Shadow-casting lights and parts | Few shadow-casting lights; `CastShadow` off on small props |
| UI | Many visible frames, frequent text changes | Hide off-screen UI; update text only when it changes |

Test on the lowest device you support. Studio's device emulator shows screen sizes, not phone performance.

### 11.9 Common mistakes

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

### Exercises

1. **Label the systems.** Take the system list from Chapter 5 and write a runner that wraps each in `debug.profilebegin` and `debug.profileend` only when a `PROFILE` flag is set, so the labels cost nothing when off. Explain why checking the flag once outside the loop beats checking it per system.
2. **A bounded cache.** Write an `LruCache.new(capacity)` with `get` and `set`, evicting the least recently used entry when full, with every operation in constant time. Test eviction order.
3. **Measure a myth yourself.** Write a benchmark comparing `for i, v in ipairs(t)`, `for i = 1, #t` with `t[i]`, and generalised iteration `for i, v in t` over a 10,000-element array. Report the numbers and what you conclude.
4. **Slicer with priorities.** Extend `TimeSlicer` with two queues, high and low priority. Each frame, high-priority work runs first; low-priority work gets only what is left of the budget but at least one item every 10 frames, so it is never starved. Test both rules with a fake clock.
5. **Heap watcher.** Write a pure function `isLeaking(samples, threshold)` that takes heap sizes sampled at the start of each identical gameplay loop and decides whether memory is growing, using a least-squares slope rather than first-versus-last. Test it with a flat noisy series and a slowly growing one.

## Chapter 12: Parallel Luau and Actors

Every phone sold today has several processor cores, and a Roblox server has several too, but by default all your scripts share one of them. Parallel Luau lets you use the others. It is not free speed: it has rules about what may run in parallel, costs for moving data between threads, and new classes of bugs. Used for the right jobs (procedural generation, AI perception, pathfinding requests, heavy maths) it can turn a 200-millisecond hitch into work that finishes in the background. Chapter 18 of the first book mentioned it in a paragraph. This chapter covers the model, the rules and the patterns, and makes Rift Raiders' rift generation parallel.

### 12.1 The model: Actors, serial and parallel phases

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

### 12.2 What is worth parallelising

Parallel Luau pays off when work is **heavy, independent and mostly computation**:

| Good candidates | Poor candidates |
| --- | --- |
| Procedural generation (noise, layouts, voxel data) | Code that mostly writes instances |
| AI perception: raycasts and overlap queries for many NPCs | Small jobs (the phase switches cost more than they save) |
| Pathfinding post-processing, steering for crowds | Code that needs results from other Actors immediately |
| Validating many client actions (hit checks) | Anything order-dependent across Actors |

Two costs decide it. **Switching phases** is not free, so tiny jobs should stay serial. And **moving data** between Actors copies it (messages) or synchronises access to it (shared tables), so a job whose input is huge and whose computation is small gains nothing.

### 12.3 Splitting work evenly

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

### 12.4 Determinism across Actors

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

### 12.5 Pattern: a worker pool with messages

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

### 12.6 Pattern: one Actor per NPC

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

### 12.7 Measuring the gain

Parallel code must be measured, because the overheads are real. In the MicroProfiler, parallel work appears on worker thread rows in the parallel phase, not on the main thread. Compare:

1. Frame time with the work serial (the same functions, called directly).
2. Frame time with the work in Actors.
3. The total CPU time across threads.

If (2) is not clearly better than (1), the job was too small, too data-heavy, or blocked on serial switches. If total CPU time rose sharply, overheads dominate. On a client, also remember that low-end phones may have few cores available to Roblox; parallel code must never be *required* for the game to run at all.

### 12.8 Bugs specific to parallel code

| Bug | Cause | Fix |
| --- | --- | --- |
| "Function cannot be called in parallel" errors | Calling an Unsafe API, or `require`, in a parallel phase | Require at the top; check thread safety in the reference; synchronise first |
| Different worlds from the same seed | Shared random state consumed in a scheduling-dependent order | One generator per chunk, seeded by coordinates |
| Two Actors destroying the same part | Both decided in parallel, then both acted in serial | Check the instance still exists (and is still parented) before acting, as Roblox's example does |
| Stutter despite parallelism | One huge message per worker; frame waits for the slowest | Many small messages; balance with `Partition` |
| Slower than serial | Data copied in messages, or a serial switch every frame | Small messages, shared tables for big results, switch only on change |

### 12.9 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Parallelising everything | Overhead exceeds the gain | Only heavy, independent computation |
| Writing instances in parallel | Errors | Compute in parallel, write after `task.synchronize()` |
| Big tables sent in messages | Copying costs more than the work | Send ids and seeds; share results via `SharedTable` |
| Reading a `SharedTable` in a hot loop | Synchronised access is slow | Copy what you need into a local table once |
| One Actor per tiny job | Thousands of Actors, hard to manage | Actors per logical unit, work balanced across them |
| Relying on parallelism for correctness on clients | Phones with few cores stutter or fail | Same results serially; parallel only for speed |

### Exercises

1. **Serial fallback.** Write a `GenPool.generate` equivalent that runs the same chunk generator serially when a `useParallel` flag is false, returning a plain table with the same keys. Explain why having both versions makes the parallel one easier to test.
2. **Balancing with estimates.** Rift chunks with ruins cost about 10 units, forests 3 and plains 1. For a rift of 64 chunks with 6 ruins, 20 forests and 38 plains and 8 workers, compute the makespan of naive round-robin assignment (chunk `i` to worker `i % 8`, in map order with ruins first) and of `Partition.balance`. Use code to check your answer.
3. **Seed quality.** Write a test that generates the first value of each chunk's `Rng` for a 64 by 64 area and checks the values look uniform: split [0, 1) into 10 buckets and check no bucket holds fewer than 300 or more than 520 of the 4,096 values.
4. **Synchronise less.** The NPC script writes an attribute only when the target changes. Rewrite the idea as a pure function `shouldWrite(previous, current)` plus a counter, and simulate 600 frames where the target changes 5 times: how many serial switches happen with and without the check?
5. **Race on destruction.** Two Actors' parallel raycasts both hit the same crate and both decide to destroy it. Write the serial part of the handler so the crate is destroyed once and only one Actor's player gets the loot, and explain why the check must happen after `task.synchronize()`.

## Chapter 13: Advanced UI with declarative frameworks

Rift Raiders' inventory holds up to 2,000 items, filterable by kind, sortable five ways, with drag-to-equip, a trade window, tooltips that compare stats, and full gamepad support. Written the way Chapter 13 of the first book wrote Shard Rush's HUD, with scripts that find frames and set their properties when something changes, a screen like that becomes a tangle: every event handler must remember every frame that depends on what it changed. **Declarative** UI turns this around: you describe what the screen should look like for a given state, and a framework works out what to change. This chapter explains how that works underneath, builds the state layer Rift Raiders uses, makes huge lists cheap with virtualisation, and shows the inventory in both of the main frameworks, React and Fusion.

### 13.1 Imperative and declarative

Imperative UI code says *how* to change the screen:

```luau
-- Imperative: every change must find and update every affected frame.
local function onCoinsChanged(coins: number)
	hud.CoinsLabel.Text = tostring(coins)
	for _, button in shop.Items:GetChildren() do
		local price = button:GetAttribute("Price") :: number
		button.BackgroundColor3 = if coins >= price then Color3.fromRGB(60, 160, 90) else Color3.fromRGB(90, 90, 90)
	end
end
```

Declarative UI says *what* the screen is, as a function of state:

```text
CoinsLabel.Text = tostring(state.coins)
each shop button's color = state.coins >= item.price ? green : grey
```

The framework keeps the screen equal to that description. Add a new place that depends on coins, and you add it to the description; nobody has to remember to update it in `onCoinsChanged`. The two dominant approaches differ in how the framework finds out what changed:

- **React** (React-lua, a Luau port of React maintained by the jsdotlua project) re-runs your component functions when their state changes, compares the new description with the old one, and applies the difference to real instances.
- **Fusion** tracks fine-grained dependencies: each property is bound to a state object, and when that state changes, only the properties that read it are updated, without re-running whole components.

### 13.2 One source of truth: a store

Whatever framework draws the screen, Rift Raiders keeps UI state in one **store**: the current inventory as the server last reported it, filters, sort order, which panel is open, the trade in progress. State changes only by **dispatching actions** to a **reducer**, a pure function from the old state and an action to the new state. The reducer never modifies the old state; it returns a new table when something changed, and the same table when nothing did. That makes "did anything change?" a single `==` comparison.

```luau
--!strict
-- Store: one place for UI state, changed only by dispatching actions to a
-- pure reducer. Listeners are told after each change; selectors read
-- derived data. The same idea as Rodux or Redux, small enough to read.
-- Runs in any Luau.

export type Action = { type: string, [string]: any }
export type Reducer<S> = (state: S, action: Action) -> S

local Store = {}
Store.__index = Store

type Fields<S> = { state: S, reducer: Reducer<S>, listeners: { (S, S) -> () }, dispatching: boolean }
export type Store<S> = setmetatable<Fields<S>, typeof(Store)>

function Store.new<S>(reducer: Reducer<S>, initial: S): Store<S>
	return setmetatable({ state = initial, reducer = reducer, listeners = {}, dispatching = false }, Store)
end

function Store.getState<S>(self: Store<S>): S
	return self.state
end

function Store.dispatch<S>(self: Store<S>, action: Action)
	assert(not self.dispatching, "reducers may not dispatch")
	self.dispatching = true
	local ok, newState = pcall(self.reducer, self.state, action)
	self.dispatching = false
	if not ok then
		error(newState, 0)
	end
	local old = self.state
	if newState == old then
		return -- nothing changed: nobody is told
	end
	self.state = newState
	for _, listener in table.clone(self.listeners) do
		listener(newState, old)
	end
end

-- Returns a function that unsubscribes.
function Store.subscribe<S>(self: Store<S>, listener: (S, S) -> ()): () -> ()
	table.insert(self.listeners, listener)
	return function()
		local i = table.find(self.listeners, listener)
		if i then
			table.remove(self.listeners, i)
		end
	end
end

-- Remembers its last input and output, so a selector called with the same
-- state (or the same slice) recomputes nothing.
function Store.memo<A, R>(fn: (A) -> R): (A) -> R
	local lastInput: any = {} -- a unique value no real input equals
	local lastOutput: any = nil
	return function(input: A): R
		if input ~= lastInput then
			lastInput = input
			lastOutput = fn(input)
		end
		return lastOutput
	end
end

return Store
```

Why this structure pays off in a large UI:

- **Every change goes through one door.** Logging dispatched actions shows exactly what happened before a bug, and the action log can be replayed in a test.
- **Reducers are pure**, so they are tested without any UI.
- **Selectors derive data**: "visible items after filtering and sorting" is computed from state, not stored, so it can never disagree with the inventory. `Store.memo` remembers the last input and output, so a selector called again with the same state does no work.

The server is the authority on inventory (Chapter 9); the store holds the client's copy. When the server sends an inventory update, the client dispatches `inventoryReplaced` or `itemAdded`, and the screen follows.

### 13.3 How reactive state works

Fusion's model, and the "signals" found in many web frameworks, rests on three ideas that fit in one module:

1. A **Value** holds a piece of state that you set directly.
2. A **Computed** derives its value from other state objects. While it runs, every state object it reads through `use` is recorded as a **dependency**.
3. When a Value is set, everything downstream is marked stale and recomputed **once**, in an order where each node's inputs are already fresh, and **observers** of changed nodes run.

```luau
--!strict
-- Reactive: the core of frameworks like Fusion, from scratch.
-- A Value holds state. A Computed derives a value from others, tracking
-- which ones it read through `use`. When a Value changes, everything that
-- depends on it is marked stale and recomputed, once, in dependency order.
-- An Observer runs a callback when what it watches changes.
-- Runs in any Luau.

local Reactive = {}

type Node = {
	kind: "value" | "computed",
	value: any,
	dependents: { [Node]: true },
	dependencies: { [Node]: true },
	compute: ((use: (Node) -> any) -> any)?,
	observers: { () -> () },
	depth: number, -- longest path from a Value; used to recompute in order
}
export type State = Node

local function use(self: Node, other: Node): any
	self.dependencies[other] = true
	other.dependents[self] = true
	self.depth = math.max(self.depth, other.depth + 1)
	return other.value
end

local function recompute(node: Node): boolean
	for dep in node.dependencies do
		dep.dependents[node] = nil -- dependencies are re-discovered every run
	end
	node.dependencies = {}
	node.depth = 0
	local new = (node.compute :: any)(function(other: Node)
		return use(node, other)
	end)
	local changed = new ~= node.value
	node.value = new
	return changed
end

function Reactive.Value(initial: any): State
	return { kind = "value", value = initial, dependents = {}, dependencies = {}, observers = {}, depth = 0 }
end

function Reactive.Computed(compute: (use: (State) -> any) -> any): State
	local node: Node = { kind = "computed", value = nil, dependents = {}, dependencies = {}, compute = compute, observers = {}, depth = 0 }
	recompute(node)
	return node
end

function Reactive.peek(node: State): any
	return node.value
end

-- Sets a Value and updates everything downstream exactly once.
function Reactive.set(node: State, newValue: any)
	assert(node.kind == "value", "only Values can be set")
	if node.value == newValue then
		return
	end
	node.value = newValue
	-- Collect every node downstream.
	local stale: { Node } = {}
	local seen: { [Node]: boolean } = {}
	local function collect(n: Node)
		for d in n.dependents do
			if not seen[d] then
				seen[d] = true
				table.insert(stale, d)
				collect(d)
			end
		end
	end
	collect(node)
	-- Recompute shallow nodes first, so each sees fresh inputs.
	table.sort(stale, function(a, b)
		return a.depth < b.depth
	end)
	local changed: { [Node]: boolean } = { [node] = true }
	for _, n in stale do
		local inputChanged = false
		for dep in n.dependencies do
			if changed[dep] then
				inputChanged = true
				break
			end
		end
		if inputChanged and recompute(n) then
			changed[n] = true
		end
	end
	for n in changed do
		for _, callback in n.observers do
			callback()
		end
	end
end

-- Calls callback whenever node's value changes. Returns a disconnect function.
function Reactive.observe(node: State, callback: () -> ()): () -> ()
	table.insert(node.observers, callback)
	return function()
		local i = table.find(node.observers, callback)
		if i then
			table.remove(node.observers, i)
		end
	end
end

return Reactive
```

The tests show the behaviour a UI needs:

```luau
local Spec = require("./Spec")
local Store = require("./Store")
local Reactive = require("./Reactive")
local Virtualize = require("./Virtualize")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

local function reducer(state, action)
	if action.type == "setFilter" then
		if state.filter == action.filter then return state end
		return { items = state.items, filter = action.filter }
	elseif action.type == "addItem" then
		local items = table.clone(state.items)
		table.insert(items, action.item)
		return { items = items, filter = state.filter }
	end
	return state
end

describe("Store", function()
	it("notifies listeners only when state changes", function()
		local store = Store.new(reducer, { items = {}, filter = "all" })
		local calls = 0
		local unsubscribe = store:subscribe(function() calls += 1 end)
		store:dispatch({ type = "setFilter", filter = "weapon" })
		store:dispatch({ type = "setFilter", filter = "weapon" }) -- same: no change
		store:dispatch({ type = "unknown" })
		expect(calls).toBe(1)
		unsubscribe()
		store:dispatch({ type = "setFilter", filter = "armor" })
		expect(calls).toBe(1)
	end)
	it("memoised selectors recompute only for new state", function()
		local store = Store.new(reducer, { items = { { kind = "weapon" }, { kind = "armor" } }, filter = "weapon" })
		local runs = 0
		local visible = Store.memo(function(state)
			runs += 1
			local out = {}
			for _, item in state.items do
				if state.filter == "all" or item.kind == state.filter then table.insert(out, item) end
			end
			return out
		end)
		expect(#visible(store:getState())).toBe(1)
		visible(store:getState())
		expect(runs).toBe(1)
		store:dispatch({ type = "setFilter", filter = "all" })
		expect(#visible(store:getState())).toBe(2)
		expect(runs).toBe(2)
	end)
	it("forbids dispatching from a reducer", function()
		local store
		store = Store.new(function(s, a)
			if a.type == "loop" then store:dispatch({ type = "x" }) end
			return s
		end, {})
		expect(function() store:dispatch({ type = "loop" }) end).toThrow("reducers may not dispatch")
	end)
end)

describe("Reactive", function()
	it("recomputes derived values and observers once per change", function()
		local coins = Reactive.Value(100)
		local price = Reactive.Value(30)
		local canAfford = Reactive.Computed(function(use) return use(coins) >= use(price) end)
		local label = Reactive.Computed(function(use)
			return if use(canAfford) then "Buy" else "Need " .. (use(price) - use(coins)) .. " more"
		end)
		local labelRuns = 0
		local seen = {}
		Reactive.observe(label, function() labelRuns += 1 table.insert(seen, Reactive.peek(label)) end)
		expect(Reactive.peek(label)).toBe("Buy")
		Reactive.set(coins, 10)
		expect(seen).toEqual({ "Need 20 more" })
		Reactive.set(coins, 15) -- canAfford stays false, but the label text changes
		expect(seen).toEqual({ "Need 20 more", "Need 15 more" })
		Reactive.set(price, 30) -- unchanged value: nothing runs
		expect(labelRuns).toBe(2)
	end)
	it("re-discovers dependencies when a branch changes", function()
		local showDetails = Reactive.Value(false)
		local details = Reactive.Value("rare rifle")
		local text = Reactive.Computed(function(use) return if use(showDetails) then use(details) else "..." end)
		Reactive.set(details, "epic rifle") -- not read yet: no effect
		expect(Reactive.peek(text)).toBe("...")
		Reactive.set(showDetails, true)
		expect(Reactive.peek(text)).toBe("epic rifle")
		Reactive.set(details, "legendary rifle")
		expect(Reactive.peek(text)).toBe("legendary rifle")
	end)
end)

describe("Virtualize", function()
	it("creates only visible rows plus a buffer", function()
		local w = Virtualize.window(2000, 48, 0, 576, 2)
		expect(w.first).toBe(1)
		expect(w.last).toBe(14) -- 12 visible + 2 buffer
		expect(w.totalHeight).toBe(96000)
		local mid = Virtualize.window(2000, 48, 4800, 576, 2)
		expect(mid.first).toBe(99) -- row 101 is at the top; 2 buffer rows above
		expect(mid.last).toBe(114)
		expect(mid.offset).toBe(98 * 48)
	end)
	it("clamps at the end and handles empty lists and grids", function()
		local w = Virtualize.window(20, 48, 99999, 576, 2)
		expect(w.last).toBe(20)
		expect(Virtualize.window(0, 48, 0, 576, 2).last).toBe(0)
		local g = Virtualize.grid(103, 5, 100, 0, 400, 1)
		expect(g.first).toBe(1)
		expect(g.last).toBe(25) -- rows 1-5 (4 visible + 1 buffer), 5 per row
	end)
end)
Spec.run()
```

All seven tests pass. Two subtleties are worth reading closely in the second reactive test. Dependencies are **re-discovered on every run**: when `showDetails` is false, the computed text does not read `details`, so changing `details` does nothing; once `showDetails` is true, it does. And an update whose value is unchanged stops there: setting the price to the price it already had runs nothing.

Real Fusion adds what this sketch omits: **scopes** that own state objects and destroy them together, instance creation bound to state, list helpers such as `ForValues` that create and destroy UI for each item, animation helpers (`Tween` and `Spring`), and careful handling of cleanup. Knowing the core makes all of that predictable.

### 13.4 Virtualised lists

An inventory with 2,000 items does not need 2,000 row frames. Only about a dozen are visible at a time. A **virtualised list** creates frames only for the visible rows plus a small buffer, and as the player scrolls, it reuses those frames for different items:

```luau
--!strict
-- Virtualize: which rows of a long list need real UI objects.
-- An inventory of 2,000 items shows about 12 rows at once; creating 2,000
-- row frames wastes memory and time. Instead, create only the visible rows
-- (plus a small buffer) and reposition them as the list scrolls.
-- Runs in any Luau.

local Virtualize = {}

export type Window = { first: number, last: number, offset: number, totalHeight: number }

-- scrollY: the canvas position at the top of the view, in pixels.
-- viewHeight: the visible height. rowHeight: height of one row.
-- buffer: extra rows above and below, so fast scrolling does not show gaps.
function Virtualize.window(count: number, rowHeight: number, scrollY: number, viewHeight: number, buffer: number): Window
	local totalHeight = count * rowHeight
	if count == 0 then
		return { first = 1, last = 0, offset = 0, totalHeight = 0 }
	end
	local maxScroll = math.max(0, totalHeight - viewHeight)
	local y = math.clamp(scrollY, 0, maxScroll)
	local first = math.max(1, math.floor(y / rowHeight) + 1 - buffer)
	local last = math.min(count, math.ceil((y + viewHeight) / rowHeight) + buffer)
	return { first = first, last = last, offset = (first - 1) * rowHeight, totalHeight = totalHeight }
end

-- Grid version: items laid out in rows of `columns`.
function Virtualize.grid(count: number, columns: number, cellHeight: number, scrollY: number, viewHeight: number, buffer: number): Window
	local rows = math.ceil(count / columns)
	local w = Virtualize.window(rows, cellHeight, scrollY, viewHeight, buffer)
	if rows == 0 then
		return w
	end
	return {
		first = (w.first - 1) * columns + 1,
		last = math.min(count, w.last * columns),
		offset = w.offset,
		totalHeight = w.totalHeight,
	}
end

return Virtualize
```

How it fits into a `ScrollingFrame`:

1. Set the canvas height to `totalHeight`, so the scroll bar is the right size for 2,000 items.
2. On each change of `CanvasPosition.Y` (and on resize), compute the window.
3. Show items `first` to `last` in a pool of row frames, positioned starting at `offset`. Rows that left the window go back to the pool.

With 48-pixel rows and a 576-pixel view, the window holds 12 visible rows plus 2 buffer rows: 14 frames instead of 2,000. Creating and laying out a frame is one of the more expensive things UI code does, so this is the single biggest performance win for large lists, in any framework.

### 13.5 The inventory in React

React-lua is installed with Wally (packages `jsdotlua/react` and `jsdotlua/react-roblox`). A component is a function from props to elements; hooks hold state and side effects:

```luau
--!strict
-- StarterPlayerScripts/Client/UI/InventoryApp (Studio, React-lua)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local React = require(ReplicatedStorage.Packages.React)
local ReactRoblox = require(ReplicatedStorage.Packages.ReactRoblox)
local Virtualize = require(ReplicatedStorage.Shared.Util.Virtualize)
local store = require(script.Parent.InventoryStore)

local e = React.createElement
local ROW_HEIGHT = 48

-- Subscribes a component to the store and re-renders when the selected data changes.
local function useSelector<T>(select: (any) -> T): T
	local value, setValue = React.useState(select(store:getState()))
	React.useEffect(function()
		return store:subscribe(function(state)
			setValue(select(state))
		end)
	end, {})
	return value
end

local function ItemRow(props: { item: any, y: number })
	return e("TextButton", {
		Size = UDim2.new(1, 0, 0, ROW_HEIGHT),
		Position = UDim2.fromOffset(0, props.y),
		Text = props.item.name,
		[React.Event.Activated] = function()
			store:dispatch({ type = "selectItem", id = props.item.id })
		end,
	})
end

local function InventoryList()
	local items = useSelector(require(script.Parent.Selectors).visibleItems)
	local scrollY, setScrollY = React.useState(0)
	local window = Virtualize.window(#items, ROW_HEIGHT, scrollY, 576, 2)
	local rows = {}
	for i = window.first, window.last do
		local item = items[i]
		rows[item.id] = e(ItemRow, { item = item, y = (i - 1) * ROW_HEIGHT })
	end
	return e("ScrollingFrame", {
		Size = UDim2.fromOffset(400, 576),
		CanvasSize = UDim2.fromOffset(0, window.totalHeight),
		[React.Change.CanvasPosition] = function(frame: ScrollingFrame)
			setScrollY(frame.CanvasPosition.Y)
		end,
	}, rows)
end

local root = ReactRoblox.createRoot(Instance.new("Folder"))
local gui = Instance.new("ScreenGui")
gui.Name = "Inventory"
gui.ResetOnSpawn = false
gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
root:render(ReactRoblox.createPortal(e(InventoryList), gui))
```

Points that matter:

- **Keys.** Rows are keyed by item id, so when the list scrolls or is re-sorted, React moves existing row instances instead of destroying and recreating them.
- **Selectors, not whole state.** `useSelector` re-renders only when the selected data changes; with `Store.memo` selectors, unrelated changes (a panel opening) do not rebuild the item list.
- **Only the window renders.** At most 14 rows exist, whatever the inventory size.

### 13.6 The inventory in Fusion

The same list in Fusion 0.3, where state objects live in a **scope** and properties bind directly to state:

```luau
--!strict
-- StarterPlayerScripts/Client/UI/InventoryFusion (Studio, Fusion 0.3)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Fusion = require(ReplicatedStorage.Packages.Fusion)
local Virtualize = require(ReplicatedStorage.Shared.Util.Virtualize)
local store = require(script.Parent.InventoryStore)
local Selectors = require(script.Parent.Selectors)

local Children, OnEvent, OnChange = Fusion.Children, Fusion.OnEvent, Fusion.OnChange
local ROW_HEIGHT = 48

local scope = Fusion.scoped(Fusion)
local items = scope:Value(Selectors.visibleItems(store:getState()))
table.insert(scope, store:subscribe(function(state)
	items:set(Selectors.visibleItems(state))
end))

local scrollY = scope:Value(0)
local window = scope:Computed(function(use)
	return Virtualize.window(#use(items), ROW_HEIGHT, use(scrollY), 576, 2)
end)
local visible = scope:Computed(function(use)
	local w, list = use(window), use(items)
	local out = {}
	for i = w.first, w.last do
		table.insert(out, { item = list[i], y = (i - 1) * ROW_HEIGHT })
	end
	return out
end)

scope:New "ScreenGui" {
	Name = "Inventory",
	ResetOnSpawn = false,
	Parent = Players.LocalPlayer:WaitForChild("PlayerGui"),
	[Children] = scope:New "ScrollingFrame" {
		Size = UDim2.fromOffset(400, 576),
		CanvasSize = scope:Computed(function(use)
			return UDim2.fromOffset(0, use(window).totalHeight)
		end),
		[OnChange "CanvasPosition"] = function(position: Vector2)
			scrollY:set(position.Y)
		end,
		[Children] = scope:ForValues(visible, function(_use, rowScope, row)
			return rowScope:New "TextButton" {
				Size = UDim2.new(1, 0, 0, ROW_HEIGHT),
				Position = UDim2.fromOffset(0, row.y),
				Text = row.item.name,
				[OnEvent "Activated"] = function()
					store:dispatch({ type = "selectItem", id = row.item.id })
				end,
			}
		end),
	},
}
```

Fusion's `ForValues` creates a button per entry of `visible`. Because entries are new tables on each recompute, this simple version recreates row buttons as the window moves; a production version keys rows by item id (Fusion's `ForPairs` with item ids as keys) so existing buttons are reused. `scope:doCleanup()` destroys everything the scope created when the screen closes, which is how Fusion avoids the leaks that hand-written UI suffers.

The APIs above follow Fusion 0.3's documentation; Fusion's API changed substantially between 0.2 and 0.3, so check the version you install.

### 13.7 Choosing between them

| Question | React-lua | Fusion |
| --- | --- | --- |
| Team knows web React | Strong fit: same concepts and hooks | New concepts to learn |
| Very frequent small updates (health bars, timers) | Re-renders components; fine with care | Updates only the bound property |
| Large component trees, shared patterns, testing tools | Mature ecosystem, testing library | Smaller ecosystem |
| Mental model | "UI is a function of state, re-run on change" | "Properties are bound to state objects" |

Both are good choices, and both work with the same store. Rift Raiders uses React for menus and inventory, because its UI team knows React, and plain property updates (driven by `Reactive`-style observers) for the in-game HUD, where a few numbers change every frame.

### 13.8 Gamepads, touch and accessibility

A third of players may use a gamepad or a touch screen. Rules that keep complex UI usable:

- **Every action reachable without a mouse.** Buttons must be selectable (`Selectable = true` on interactive elements) and reachable with the D-pad. Set `GuiService.SelectedObject` to a sensible first element when a menu opens, and restore it when a submenu closes.
- **Explicit navigation where the automatic order is wrong.** `NextSelectionUp`, `NextSelectionDown` and friends override the engine's guess between elements.
- **Touch targets at least 44 pixels**, and nothing important under the thumbs' resting positions.
- **Do not rely on colour alone.** Rarity is shown by colour and by an icon or label, for colour-blind players.
- **Text scales.** Use `TextScaled` sparingly; prefer layouts with `UITextSizeConstraint` and enough room for longer translations.
- **Localisation.** Rift Raiders' UI strings go through the localisation table, never concatenated from pieces, because word order differs between languages. Use format strings with named parameters ("Need {amount} more") so translators can move the number.

### 13.9 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| UI state scattered across instances | Screens disagree with each other and with the server | One store; UI derives from it |
| Reducers that modify old state | Changes go unnoticed (same table), or undo breaks | Return new tables for changes, the same table for no change |
| Creating a frame per item for long lists | Slow opening, high memory | Virtualise |
| Unkeyed lists | Rows recreated on every change; scroll position and focus lost | Key by stable item id |
| Subscribing components to the whole store | Every change re-renders everything | Memoised selectors per component |
| Forgetting cleanup | Connections and instances leak each time a menu opens | Scopes (Fusion) or effect cleanups (React) |
| Mouse-only interactions | Gamepad and touch players cannot use the screen | Selection, navigation and large targets |

### Exercises

1. **Sorting reducer.** Add `setSort` with modes `name`, `rarity`, `newest` to the inventory reducer and a memoised `visibleItems` selector that filters and sorts. Test that dispatching the current sort mode again does not notify listeners.
2. **Undo.** Write `withUndo(reducer)` that wraps any reducer so an `undo` action restores the previous state, keeping up to 20 states. Test undoing a filter change twice.
3. **Diamond dependencies.** In the reactive core, create `a`, then `b = a * 2` and `c = a + 1`, then `d = b + c`. Set `a` and count how many times `d` recomputes. Explain why sorting by depth matters for this shape.
4. **Variable row heights.** Some inventory rows are expanded (96 pixels) and others collapsed (48). Write `windowVariable(heights, scrollY, viewHeight, buffer)` using a prefix sum of heights and binary search, so finding the window is logarithmic in the number of rows. Test it against a brute-force scan.
5. **Selection memory.** Write a pure `SelectionStack` with `push(menuId, selectedId)` and `pop()` that remembers which element was selected in each menu, so closing a submenu returns the gamepad selection to where it was. Test nested menus three deep.

## Chapter 14: Procedural generation

Every rift in Rift Raiders is new: a different arrangement of rooms, corridors, crates and drones, generated from a seed when the squad drops in. Procedural generation gives a small team endless content, but only if the generator is reliable: every rift must be playable (every room reachable, the beacon far enough from the spawn, no props blocking doors), the same seed must always give the same rift (so a "daily rift" seed means the same map for everyone, and bugs can be reproduced), and generation must finish in under a second without freezing the server. This chapter builds Rift Raiders' generators: a room graph with guaranteed connectivity, noise-based terrain, evenly scattered props, and loot tables with bad-luck protection, all tested, all seeded.

### 14.1 Rules for generators

Three rules apply to every generator in this chapter:

1. **Everything comes from the seed.** Generators take a seed and draw every random number from an `Rng` created from it (Chapter 4), never from `math.random` or an unseeded `Random`. Different subsystems get their own generators, forked from the rift seed with a salt (`rng:fork(1)` for layout, `rng:fork(2)` for props), so adding a prop type does not change the room layout.
2. **Generate, then validate.** A generator can produce a bad result for some seeds. Check every result against the rules that make a rift playable, and if a seed fails, move to the next seed deterministically (`seed + 1`), so the outcome is still reproducible.
3. **Separate data from instances.** The generator produces plain data (rooms, edges, positions). A separate builder turns data into parts and terrain, in serial, time-sliced (Chapter 11). The data can be tested anywhere; only the builder needs Roblox.

### 14.2 The room graph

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

#### Walkthrough: from graph to geometry

The builder turns the layout into a level:

1. For each room, fill a floor and walls with parts or terrain (`Terrain:FillBlock` with the zone's material).
2. For each edge, carve an L-shaped corridor between the two rooms' centres: along x first, then along z (or the other way, chosen by the edge's own forked random generator, so corridors vary).
3. Cut doorways where corridors meet walls.
4. Place props (Section 14.4), crates (Section 14.5) and drone spawn points in rooms, never in corridors or doorways.
5. Put the spawn pad and the beacon in their rooms.

Each step is a list of small jobs pushed to the time slicer, so building a rift costs a few milliseconds per frame over a second or two, during the drop-in animation, instead of one long freeze.

### 14.3 Terrain from noise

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

### 14.4 Scattering props evenly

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

### 14.5 Loot tables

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

### 14.6 Validation and reroll

Rift Raiders validates every generated rift before building it:

| Rule | Why |
| --- | --- |
| At least 12 rooms placed | Fewer means rejection sampling failed; the rift is too small |
| Every room reachable from the spawn | Guaranteed by the spanning tree, but checked anyway |
| Beacon at least 3 corridors from the spawn | Extraction must be a journey |
| No prop within 6 studs of a doorway | Props must not block paths |
| Instance count under the budget (Chapter 11) | Performance on phones |

If a check fails, the generator tries `seed + 1`, up to 10 times, and logs the failing seed so the generator can be fixed. Because the reroll is deterministic, the original seed still identifies the rift that was actually played.

### 14.7 Seeds players can share

Rift Raiders' weekly challenge is a fixed seed that every squad plays, with a leaderboard of extraction times. That only works if:

- **The generator never changes for a published seed.** Golden tests (Chapter 4) lock the output of the challenge seeds. A change that alters them must wait until the next week's seed.
- **The seed is the only input.** No generation step may depend on the server, the time, the number of players or the order in which Actors finish.
- **Generator versions are recorded.** Each rift stores `{ seed, generatorVersion }`; if the generator must change mid-week to fix a crash, old seeds keep using the old version's code path.

### 14.8 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| `math.random` or unseeded `Random` in generators | Same seed, different map | `Rng` from the seed; fork per subsystem |
| One generator shared by all subsystems | Adding a feature changes every existing map | Fork a generator per subsystem with a fixed salt |
| No validation | Some seeds produce unplayable rifts | Validate, reroll deterministically, log |
| Independent random positions for props | Clumps and bare patches | Poisson-disk sampling |
| Building a whole rift in one frame | Long freeze when a squad drops in | Time-slice the builder; parallel for heavy maths |
| Rolling loot when crates spawn | Contents can be read in advance | Roll on open, on the server |
| Changing the generator for live challenge seeds | Leaderboards compare different maps | Golden tests; versioned generators |

### Exercises

1. **Corridor carving.** Write `corridorCells(a, b, rng)` that returns the grid cells of an L-shaped corridor between two room centres, choosing x-first or z-first with the given generator. Test that the path is connected (each cell touches the next) and starts and ends in the right cells.
2. **Rooms of a minimum count.** Add validation that rejects layouts with fewer than 12 rooms and rerolls with `seed + 1`, up to 10 times. Find a set of options where rerolls actually happen, and report how often.
3. **Loot table checker.** Write a function that walks every loot table and reports entries with non-positive weights, references to unknown tables, cycles between tables, and items not in the item catalogue. Test it with a table that has one of each problem.
4. **Pity tuning.** With a 1 percent base chance and a 150-roll guarantee, simulate a million rolls and report the effective average chance of a jackpot. What guarantee gives an effective average of 2 percent?
5. **Biome blending.** Write `biomeAt(seed, x, z)` that uses a second, low-frequency noise to choose between "plains", "ruins" and "crystal" biomes, with thresholds chosen so each covers roughly a third of a large area. Measure the actual shares on a 512 by 512 grid.

## Chapter 15: Live operations

Launch is the start of a game's life, not the end. Rift Raiders ships an update every two weeks, runs an event most weekends, tests new features on a slice of players before everyone gets them, and keeps a set of switches that can turn off a broken system in seconds without a new release. Chapter 21 of the first book covered publishing and the basics of running a live game. This chapter is the machinery behind a game that changes every week without breaking: experience configs and feature flags, an event calendar, rolling updates that move players off old servers safely, kill switches, and what to do when something goes wrong at 2 a.m.

### 15.1 What changes, and how

| Change | Mechanism | Speed | Example |
| --- | --- | --- | --- |
| Code and content | A release (Chapter 3) | Days: build, test, publish | A new zone |
| Tuning values | Experience configs | About a minute | Drone health, shop prices |
| Feature exposure | Feature flags in configs | About a minute | New HUD for 10 percent of players |
| Scheduled events | An event calendar in configs | Prepared ahead, switches on by itself | Double loot weekend |
| Emergency off | Kill-switch flags | Seconds to a minute | Disable trading after a duplication report |

The rule from Chapter 2 still holds: live config is for what must change without a release. Everything else stays in code, where it is reviewed and tested.

### 15.2 Experience configs and ConfigService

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

### 15.3 Feature flags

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

### 15.4 An event calendar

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

### 15.5 Rolling updates and soft shutdowns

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

### 15.6 Kill switches

A kill switch is a flag, read on every use, that turns off one risky system. Rift Raiders has kill switches for trading, the shop, crafting, cross-server parties, the weekly challenge and each new feature in its first month. When support sees reports of duplicated items at 2 a.m., the on-call developer flips `killSwitches.trading` on the dashboard, and within a minute every server refuses new trades with a friendly message. That stops the damage while the bug is found; the audit log (Chapter 9) then finds every affected item.

Rules for kill switches:

- **Checked at the point of action**, on the server, every time: "can this trade start?", not once at boot.
- **Fail safe**: if configs cannot be read, assume the last known value, not "off".
- **Tested**: a test flips each switch and checks the feature refuses cleanly. A kill switch nobody has tried is a guess.

### 15.7 When things go wrong

Rift Raiders' incident routine is short and written down before it is needed:

1. **Stop the damage.** Kill switch, or roll back. Rolling back means publishing the previous build from CI (a tagged build is one command), not fixing forward under pressure.
2. **Tell players.** A short message in-game and on the community channels: what is affected, that it is being fixed, and that items will be restored if they were lost.
3. **Find the cause** with logs, the audit log and the analytics dashboards (Chapter 16).
4. **Repair data** with tested scripts: restore profiles from versions (Chapter 9), remove duplicated items found by the duplicate detector.
5. **Write it up** within a week: what happened, why the tests did not catch it, and what changes (a new test, a new alert, a new kill switch). The aim is learning, not blame.

Alerts make step 1 fast. Rift Raiders' servers report error counts, heartbeat rate, data store failure rate and economy totals to an external monitoring service once a minute through `HttpService`. An alert fires when errors double compared with the same hour last week, or when currency created per hour jumps far above normal, which is the signature of a duplication or reward bug.

### 15.8 Moderation and community

A live game is also a community. Requirements and good practice:

- **Text from players** is always filtered through `TextService` before other players see it, including names of things players create (Chapter 21 of the first book).
- **Reports** from players go to a moderation queue with evidence (chat lines, positions, recent actions), not straight to automatic bans.
- **Bans** use `Players:BanAsync` with a clear display reason and a private reason recording the evidence (Chapter 7). Keep an appeal route.
- **Policy differences by region and age** are handled with `PolicyService:GetPolicyInfoForPlayerAsync`, which reports, for example, whether paid random items or certain social links are allowed for that player. Check it before showing those features.
- **Communication** in a regular, predictable rhythm: patch notes for every release, an events calendar players can see, honest messages when something breaks.

### 15.9 Common mistakes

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

### Exercises

1. **Validate config values.** Write a `Check`-based validator for a `tuning` config value `{ droneHealth: number (50 to 5000), lootMultiplier: number (0 to 5), riftMinutes: integer (5 to 30) }` that returns the validated table or the defaults, and logs which key was bad.
2. **Staged rollout plan.** Write `rolloutAt(startTime, now)` returning the rollout percentage for a plan of 1 percent for a day, 10 percent for two days, 50 percent for two days, then 100 percent. Combine it with `Flags.isOn` and test a player in bucket 7 at several times.
3. **Countdown text.** Write `describeNextChange(events, now)` returning text such as "Crystal Storm starts in 2h 05m" or "Double Loot ends in 14m", choosing the soonest change. Test it at three times.
4. **Kill switch test.** Write a pure `TradeGate.canStart(killSwitches, flags, userIds, version)` and tests showing that the kill switch overrides everything, including testers on the allow list.
5. **Message versioning.** A cross-server invite message changes from `{ squad, from }` to `{ v = 2, squadId, fromUserId, expiresAt }`. Write a `decodeInvite(message)` that accepts both formats and rejects anything else, and explain when the version 1 branch can be deleted.

## Chapter 16: Analytics, economy and monetization

The first book's Chapter 17 sold a game pass and a developer product and granted them exactly once. This chapter is about the decisions around them: what to measure, how to tell whether a change helped, how to keep an in-game economy from inflating, how subscriptions work, and where fair monetization ends. Most of the code is pure and tested, because the hard part of this work is not calling `AnalyticsService` but deciding what the numbers mean.

### 16.1 Decide the questions first

Logging everything produces dashboards nobody reads. Rift Raiders starts from the questions the team must answer every release:

| Question | Measure | Event |
| --- | --- | --- |
| Do new players understand the game? | Share reaching each onboarding step | Onboarding funnel |
| Is a rift too hard? | Start, complete and fail counts per rift tier | Progression events |
| Is the economy healthy? | Coins created and destroyed per day, by source and sink | Economy events |
| Does the shop work? | View, select, confirm, purchase rates | Shop funnel |
| Did this change help? | Difference between test groups, with its uncertainty | Any of the above, split by test group |

Everything else is optional. A metric earns its place when someone would change the game because of it.

### 16.2 The analytics events

`AnalyticsService` sends events to the Creator Hub's analytics dashboards. The documentation states that events can only be sent from the server and only in published games, not from Studio. The methods Rift Raiders uses, with their parameters as the reference lists them:

| Method | Parameters (after `player`) | Used for |
| --- | --- | --- |
| `LogOnboardingFunnelStepEvent` | `step, stepName, customFields?` | The first-session tutorial |
| `LogFunnelStepEvent` | `funnelName, funnelSessionId, step, stepName, customFields?` | Recurring funnels such as the shop |
| `LogProgressionStartEvent`, `LogProgressionCompleteEvent`, `LogProgressionFailEvent` | `progressionPathName, level, levelName, customFields?` | Rift tiers |
| `LogEconomyEvent` | `flowType, currencyType, amount, endingBalance, transactionType, itemSku, customFields?` | Every coin and crystal in or out |
| `LogCustomEvent` | `eventName, value?, customFields?` | Anything else worth counting |

Details that matter:

- **Economy events** use `Enum.AnalyticsEconomyFlowType.Source` (coins entering) or `Sink` (coins leaving). The amount is always positive, even for sinks, and `endingBalance` is the balance **after** the transaction. Standard transaction types come from `Enum.AnalyticsEconomyTransactionType` (`IAP`, `TimedReward`, `Onboarding`, `Shop`, `Gameplay`, `ContextualPurchase`), passed by `.Name`; you can also use your own names.
- **Custom fields** are a dictionary with up to three keys, `Enum.AnalyticsCustomFieldKeys.CustomField01.Name` to `CustomField03.Name`. Values must be strings, and there can be at most 8,000 unique combinations of values across the three fields. Any other key is ignored.
- **Limits** to design around: five currencies on the economy dashboard, 20 transaction types, 100 item SKUs, 10 funnels, and funnel steps numbered 1 to 100.
- **Funnel sessions.** A recurring funnel needs a `funnelSessionId` that is the same for every step of one attempt and new for the next attempt; `HttpService:GenerateGUID(false)` is the usual source. Without it, three shop visits look like one visit with three views.

The 8,000-combination limit is the one teams hit by accident: put a player's exact level in a custom field and you spend 200 combinations on one field. Rift Raiders always turns numbers into coarse ranges first, and keeps a guard that counts distinct names so a bug cannot flood the dashboard:

```luau
--!strict
-- Telemetry: keeps Rift Raiders' analytics events inside the dashboard's
-- limits, and turns numbers into coarse labels for custom fields.
-- The server's AnalyticsService calls go through this first (Chapter 16).
-- Runs in any Luau.

export type Limits = {
	currencies: number,
	transactionTypes: number,
	skus: number,
	funnels: number,
	customCombos: number,
}

local Telemetry = {}
Telemetry.__index = Telemetry

-- From the AnalyticsService documentation (checked December 2026).
local DEFAULT_LIMITS: Limits = {
	currencies = 5,
	transactionTypes = 20,
	skus = 100,
	funnels = 10,
	customCombos = 8000,
}

type TelemetryFields = {
	limits: Limits,
	seen: { [string]: { [string]: boolean } },
	counts: { [string]: number },
	rejected: { [string]: number },
}
export type Telemetry = setmetatable<TelemetryFields, typeof(Telemetry)>

function Telemetry.new(limits: Limits?): Telemetry
	return setmetatable({
		limits = limits or DEFAULT_LIMITS,
		seen = {},
		counts = {},
		rejected = {},
	}, Telemetry)
end

-- Records a value of a kind ("currencies", "skus", ...) and says whether it
-- is still within the limit. Values seen before are always fine.
function Telemetry.admit(self: Telemetry, kind: string, value: string): boolean
	local seen = self.seen[kind]
	if seen == nil then
		seen = {}
		self.seen[kind] = seen
		self.counts[kind] = 0
	end
	if seen[value] then
		return true
	end
	local limit = (self.limits :: any)[kind] :: number
	if self.counts[kind] >= limit then
		self.rejected[kind] = (self.rejected[kind] or 0) + 1
		return false
	end
	seen[value] = true
	self.counts[kind] += 1
	return true
end

-- Checks an economy event's names. Returns false and a reason when logging
-- it would add a currency, type or SKU past the limit.
function Telemetry.economy(self: Telemetry, currency: string, transactionType: string, sku: string?, fields: { string }?): (boolean, string?)
	if not self:admit("currencies", currency) then
		return false, "too many currencies: " .. currency
	end
	if not self:admit("transactionTypes", transactionType) then
		return false, "too many transaction types: " .. transactionType
	end
	if sku and not self:admit("skus", sku) then
		return false, "too many item SKUs: " .. sku
	end
	if fields and not self:admit("customCombos", table.concat(fields, "\0")) then
		return false, "too many custom field combinations"
	end
	return true, nil
end

-- A coarse label for a number, so custom fields stay few: with edges
-- {10, 20, 50}, 7 -> "<10", 15 -> "10-19", 75 -> "50+".
function Telemetry.rangeLabel(n: number, edges: { number }): string
	if n < edges[1] then
		return "<" .. edges[1]
	end
	for i = 1, #edges - 1 do
		if n < edges[i + 1] then
			return edges[i] .. "-" .. (edges[i + 1] - 1)
		end
	end
	return edges[#edges] .. "+"
end

Telemetry.DEFAULT_LIMITS = DEFAULT_LIMITS

return Telemetry
```

The server-side wrapper puts the guard in front of the real calls. Every gameplay system calls `TelemetryService`, never `AnalyticsService` directly:

```luau
--!strict
-- ServerScriptService/Server/Services/Telemetry/TelemetryService (Studio)
local AnalyticsService = game:GetService("AnalyticsService")
local Telemetry = require(script.Parent.Telemetry)

local TelemetryService = { name = "TelemetryService", dependencies = {} }
local guard = Telemetry.new()
local FIELD = {
	Enum.AnalyticsCustomFieldKeys.CustomField01.Name,
	Enum.AnalyticsCustomFieldKeys.CustomField02.Name,
	Enum.AnalyticsCustomFieldKeys.CustomField03.Name,
}

local function fieldsOf(values: { string }?): { [string]: string }?
	if values == nil then
		return nil
	end
	local out = {}
	for i, v in values do
		out[FIELD[i]] = v
	end
	return out
end

-- source: amount is positive; balance is the balance after the change.
function TelemetryService:coins(player: Player, isSource: boolean, amount: number,
	balance: number, transactionType: string, sku: string?, fields: { string }?)
	local ok, reason = guard:economy("Coins", transactionType, sku, fields)
	if not ok then
		warn("telemetry dropped: " .. tostring(reason))
		return
	end
	AnalyticsService:LogEconomyEvent(
		player,
		if isSource then Enum.AnalyticsEconomyFlowType.Source else Enum.AnalyticsEconomyFlowType.Sink,
		"Coins",
		amount,
		balance,
		transactionType,
		sku or "",
		fieldsOf(fields)
	)
end

function TelemetryService:riftCompleted(player: Player, tier: number, squadSize: number)
	AnalyticsService:LogProgressionCompleteEvent(player, "Rifts", tier, "Tier " .. tier,
		fieldsOf({ "Squad " .. squadSize, Telemetry.rangeLabel(player.AccountAge, { 7, 30, 365 }) }))
end

return TelemetryService
```

When a rift ends, `RiftService` calls `TelemetryService:coins(player, true, reward, newBalance, Enum.AnalyticsEconomyTransactionType.Gameplay.Name, "RiftReward", { "Tier " .. tier })`. The account-age label turns a number with thousands of values into four.

### 16.3 Economy design: faucets and sinks

Coins enter the economy through **faucets** (rift rewards, daily rewards, purchases) and leave through **sinks** (upgrades, repair fees, consumables, cosmetics). If faucets outrun sinks for long, balances grow, prices stop meaning anything, and the newest players feel poor next to everyone else. The healthy sign is a **sink-to-faucet ratio** near 1 for established players, with balances growing slowly.

The trap is that most sinks end. Upgrades stop when a player reaches the top level, and from that moment every coin they earn piles up. Rift Raiders simulates its economy before players find this out:

```luau
--!strict
-- EconomySim: a small simulation of Rift Raiders' coin economy, to see where
-- balances go before real players find out. Players play a random number of
-- rifts a day, earn coins (faucets), pay repair fees and buy upgrades (sinks).
-- Runs in any Luau.
local Rng = require("./Rng")

export type Config = {
	players: number,
	days: number,
	maxRiftsPerDay: number, -- each player plays 0..max rifts a day
	reward: (level: number) -> number, -- coins per rift
	repairFee: number, -- fraction of the reward paid back after each rift
	upgradeCost: (level: number) -> number, -- cost to go from level to level + 1
	maxLevel: number,
	consumable: { cost: number, chance: number }?, -- optional repeatable sink
	prestigeCost: ((tier: number) -> number)?, -- optional endless sink after max level
	onEvent: ((flow: "Source" | "Sink", amount: number, transactionType: string) -> ())?,
}

export type Day = {
	created: number, -- coins entering the economy that day
	destroyed: number, -- coins leaving it
	medianCoins: number,
	medianLevel: number,
	maxedPercent: number,
	medianPrestige: number,
}

local EconomySim = {}

local function median(list: { number }): number
	local sorted = table.clone(list)
	table.sort(sorted)
	return sorted[(#sorted + 1) // 2]
end

function EconomySim.run(config: Config, seed: number): { Day }
	local rng = Rng.new(seed)
	local coins, levels = table.create(config.players, 0), table.create(config.players, 0)
	local prestige = table.create(config.players, 0)
	local days = {}
	local emit = config.onEvent or function(_flow: "Source" | "Sink", _amount: number, _type: string) end
	for _ = 1, config.days do
		local created, destroyed = 0, 0
		for i = 1, config.players do
			local rifts = rng:int(0, config.maxRiftsPerDay)
			for _ = 1, rifts do
				local reward = config.reward(levels[i])
				local fee = math.floor(reward * config.repairFee)
				coins[i] += reward - fee
				created += reward
				destroyed += fee
				emit("Source", reward, "Gameplay")
				emit("Sink", fee, "Repair")
				local consumable = config.consumable
				if consumable and coins[i] >= consumable.cost and rng:next() < consumable.chance then
					coins[i] -= consumable.cost
					destroyed += consumable.cost
					emit("Sink", consumable.cost, "Consumable")
				end
			end
			while levels[i] < config.maxLevel and coins[i] >= config.upgradeCost(levels[i]) do
				local cost = config.upgradeCost(levels[i])
				coins[i] -= cost
				destroyed += cost
				emit("Sink", cost, "Upgrade")
				levels[i] += 1
			end
			local prestigeCost = config.prestigeCost
			if prestigeCost and levels[i] >= config.maxLevel then
				while coins[i] >= prestigeCost(prestige[i]) do
					local cost = prestigeCost(prestige[i])
					coins[i] -= cost
					destroyed += cost
					emit("Sink", cost, "Prestige")
					prestige[i] += 1
				end
			end
		end
		local maxed = 0
		for i = 1, config.players do
			if levels[i] >= config.maxLevel then
				maxed += 1
			end
		end
		table.insert(days, {
			created = created,
			destroyed = destroyed,
			medianCoins = median(coins),
			medianLevel = median(levels),
			maxedPercent = 100 * maxed / config.players,
			medianPrestige = median(prestige),
		})
	end
	return days
end

return EconomySim
```

The simulation runs 1,000 players for 90 days, each playing 0 to 6 rifts a day. Rewards grow with level (100 + 20 per level), 10 percent goes to repair fees, and upgrades to level 10 cost 500 × 1.35 per level. Three designs, seed 7:

| Design | Day 45 median coins | Day 90 median coins | Players at max level, day 90 | Sink/faucet, day 90 |
| --- | --- | --- | --- | --- |
| Upgrades only | 3,734 | 34,952 | 100% | 0.10 |
| Plus a 200-coin consumable bought on 15% of rifts | 2,840 | 24,604 | 100% | 0.20 |
| Plus endless prestige tiers (5,000 × 1.15 per tier) | 3,470 | 4,607 | 100% | 1.02 |

With upgrades alone, the median balance grows almost tenfold in the 45 days after players max out, and only a tenth of earned coins leave the economy. A fixed-price consumable helps a little but cannot keep up with a reward that has grown with level. Prestige tiers, a cosmetic rank with an escalating price and no end, keep the ratio near 1, and the median balance grows by about a third between day 45 and day 90 instead of almost tenfold. (Exercise 16.5 tunes the tiers until it barely grows at all.) The lessons Rift Raiders took:

- **Every faucet needs a sink that scales with it.** If rewards grow with level, the late-game sink must grow too.
- **Simulate before launch, then compare with real data.** The simulation is only as good as its assumptions; the economy dashboard tells you whether players really play six rifts a day. Fit the simulation's parameters to the dashboard and rerun it before every economy change.
- **Watch the median and the top 1 percent.** Duplication bugs and bots show up first as a top 1 percent that grows far faster than the median.

### 16.4 A/B testing

An A/B test shows two versions of something to two random groups and compares an outcome. Rift Raiders' tests are assigned with the same stable bucketing as feature flags (Chapter 15), with a separate salt per test:

```luau
--!strict
-- ABTest: stable variant assignment and the statistics to read a result.
-- assign() uses the same bucketing as feature flags (Chapter 15).
-- twoProportion() is the standard two-proportion z-test; sampleSize() is the
-- matching per-arm sample size. Runs in any Luau.
local Flags = require("./Flags")

export type Variant = { name: string, percent: number }
export type Result = {
	rateA: number,
	rateB: number,
	diff: number, -- rateB - rateA
	z: number,
	p: number, -- two-sided
	low: number, -- 95% confidence interval for diff
	high: number,
}

local ABTest = {}

-- Variants' percents must add up to 100.
function ABTest.assign(userId: number, testName: string, variants: { Variant }): string
	local bucket = Flags.bucket(userId, "ab:" .. testName)
	local edge = 0
	for _, v in variants do
		edge += v.percent
		if bucket < edge then
			return v.name
		end
	end
	error("variant percents for " .. testName .. " add up to " .. edge .. ", not 100")
end

-- Standard normal CDF via the Abramowitz and Stegun 7.1.26 erf
-- approximation (absolute error below 1.5e-7).
function ABTest.normalCdf(z: number): number
	local x = math.abs(z) / math.sqrt(2)
	local t = 1 / (1 + 0.3275911 * x)
	local poly = t * (0.254829592 + t * (-0.284496736 + t * (1.421413741 + t * (-1.453152027 + t * 1.061405429))))
	local erf = 1 - poly * math.exp(-x * x)
	return if z >= 0 then 0.5 * (1 + erf) else 0.5 * (1 - erf)
end

function ABTest.twoProportion(convA: number, nA: number, convB: number, nB: number): Result
	local pA, pB = convA / nA, convB / nB
	local pooled = (convA + convB) / (nA + nB)
	local se0 = math.sqrt(pooled * (1 - pooled) * (1 / nA + 1 / nB))
	local z = if se0 > 0 then (pB - pA) / se0 else 0
	local p = 2 * (1 - ABTest.normalCdf(math.abs(z)))
	local se = math.sqrt(pA * (1 - pA) / nA + pB * (1 - pB) / nB)
	local diff = pB - pA
	return { rateA = pA, rateB = pB, diff = diff, z = z, p = p, low = diff - 1.959964 * se, high = diff + 1.959964 * se }
end

-- Players needed per arm to detect a change from baseRate to targetRate
-- with 5% false positives (two-sided) and 80% power.
function ABTest.sampleSize(baseRate: number, targetRate: number): number
	local zAlpha, zBeta = 1.959964, 0.841621
	local mean = (baseRate + targetRate) / 2
	local a = zAlpha * math.sqrt(2 * mean * (1 - mean))
	local b = zBeta * math.sqrt(baseRate * (1 - baseRate) + targetRate * (1 - targetRate))
	return math.ceil((a + b) ^ 2 / (targetRate - baseRate) ^ 2)
end

return ABTest
```

Reading a test needs statistics, because random groups differ by chance. `twoProportion` takes conversions and group sizes for A and B and returns the difference, a **p-value** (how often a difference at least this large would appear by chance if there were no real effect) and a **95 percent confidence interval** for the difference. `sampleSize` says how many players each group needs to detect a given change: to see a conversion rate move from 10 to 12 percent with the usual 5 percent false-positive rate and 80 percent power, each group needs **3,841** players, which matches the standard formula's result computed independently in Python.

The tests check that the statistics behave as claimed by simulating experiments:

```luau
local Spec = require("./Spec")
local ABTest = require("./ABTest")
local EconomySim = require("./EconomySim")
local Telemetry = require("./Telemetry")
local Rng = require("./Rng")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

describe("ABTest statistics", function()
	it("normal CDF matches reference values", function()
		expect(math.abs(ABTest.normalCdf(1.96) - 0.9750021)).toBeLessThan(1e-6)
		expect(math.abs(ABTest.normalCdf(-1) - 0.1586553)).toBeLessThan(1e-6)
		expect(math.abs(ABTest.normalCdf(2.5) - 0.9937903)).toBeLessThan(1e-6)
	end)
	it("sample size matches the textbook formula", function()
		expect(ABTest.sampleSize(0.10, 0.12)).toBe(3841)
	end)
	it("assignment is stable and close to the requested split", function()
		local variants = { { name = "control", percent = 50 }, { name = "bigButton", percent = 50 } }
		local counts = { control = 0, bigButton = 0 }
		for id = 1, 20000 do
			local v = ABTest.assign(id, "shopButton", variants)
			expect(ABTest.assign(id, "shopButton", variants)).toBe(v)
			counts[v] += 1
		end
		print(string.format("    split: %d control, %d bigButton", counts.control, counts.bigButton))
		expect(math.abs(counts.control - 10000)).toBeLessThan(400)
	end)
	local function simulate(rateA, rateB, n, trials, seed)
		local rng = Rng.new(seed)
		local significant = 0
		for _ = 1, trials do
			local a, b = 0, 0
			for _ = 1, n do
				if rng:next() < rateA then a += 1 end
				if rng:next() < rateB then b += 1 end
			end
			if ABTest.twoProportion(a, n, b, n).p < 0.05 then
				significant += 1
			end
		end
		return significant / trials
	end
	it("an A/A test is 'significant' about 5% of the time", function()
		local rate = simulate(0.10, 0.10, 3841, 400, 11)
		print(string.format("    A/A false positives: %.1f%%", rate * 100))
		expect(rate).toBeGreaterThan(0.02)
		expect(rate).toBeLessThan(0.09)
	end)
	it("a real 10% -> 12% change is detected about 80% of the time at that size", function()
		local rate = simulate(0.10, 0.12, 3841, 400, 12)
		print(string.format("    power: %.1f%%", rate * 100))
		expect(rate).toBeGreaterThan(0.74)
		expect(rate).toBeLessThan(0.86)
	end)
end)

describe("EconomySim", function()
	local function config(extra)
		local c = {
			players = 1000, days = 90, maxRiftsPerDay = 6,
			reward = function(level) return 100 + 20 * level end,
			repairFee = 0.1,
			upgradeCost = function(level) return math.floor(500 * 1.35 ^ level) end,
			maxLevel = 10,
		}
		for k, v in extra do c[k] = v end
		return c
	end
	it("is deterministic for a seed", function()
		expect(EconomySim.run(config({ days = 20 }), 3)).toEqual(EconomySim.run(config({ days = 20 }), 3))
	end)
	it("upgrades alone stop sinking coins once players max out", function()
		local days = EconomySim.run(config({}), 7)
		local d90 = days[90]
		expect(d90.maxedPercent).toBe(100)
		expect(d90.destroyed / d90.created).toBeLessThan(0.15)
		expect(d90.medianCoins).toBeGreaterThan(days[45].medianCoins * 5)
	end)
	it("an endless escalating sink keeps balances in check", function()
		local days = EconomySim.run(config({ prestigeCost = function(tier) return math.floor(5000 * 1.15 ^ tier) end }), 7)
		local d90 = days[90]
		expect(d90.destroyed / d90.created).toBeGreaterThan(0.85)
		expect(d90.medianCoins).toBeLessThan(days[45].medianCoins * 2)
	end)
end)

describe("Telemetry", function()
	it("admits up to the limit and remembers what it saw", function()
		local t = Telemetry.new()
		for i = 1, 5 do
			expect((t:economy("Currency" .. i, "Gameplay"))).toBe(true)
		end
		local ok, reason = t:economy("Currency6", "Gameplay")
		expect(ok).toBe(false)
		expect(reason).toBe("too many currencies: Currency6")
		expect((t:economy("Currency1", "Shop", "Sword"))).toBe(true)
		expect(t.rejected.currencies).toBe(1)
	end)
	it("labels ranges", function()
		local edges = { 10, 20, 50 }
		expect(Telemetry.rangeLabel(7, edges)).toBe("<10")
		expect(Telemetry.rangeLabel(10, edges)).toBe("10-19")
		expect(Telemetry.rangeLabel(49, edges)).toBe("20-49")
		expect(Telemetry.rangeLabel(75, edges)).toBe("50+")
	end)
end)

Spec.run()
```

All ten tests pass. In 400 simulated **A/A tests** (both groups identical) at 3,841 players per group, 5.8 percent came out "significant", close to the expected 5 percent. In 400 simulated tests with a real change from 10 to 12 percent, 82.8 percent were detected, close to the planned 80 percent power. A 50/50 split over 20,000 user ids gave 10,137 and 9,863.

Rules Rift Raiders follows:

1. **Decide the metric, the sample size and the end date before starting.** Then read the result once, at the end.
2. **Do not stop when the p-value first dips below 0.05.** Checking every day and stopping at the first "significant" result raises the false-positive rate far above 5 percent (Exercise 16.3 measures how far).
3. **Count by player, not by event.** One enthusiastic player opening the shop 40 times is one player.
4. **Check the split.** If a 50/50 test has 10,000 and 8,500 players, assignment or logging is broken, and the result means nothing.
5. **Guard metrics.** A shop change that lifts purchases but lowers day-7 retention is a loss. Pick one or two metrics that must not get worse.
6. **Run an A/A test once** on a new pipeline. It tests the whole chain, from assignment to dashboard.

Experience configs can also serve different values per player using conditions, read with `ConfigService:GetConfigForPlayerAsync`; check the current Configs documentation for the experiment features Roblox offers on top of that. Rift Raiders logs its own test group as a custom field on the relevant events (for example `"shopButton:bigButton"`), so results can be split on the dashboard whichever tool assigns the groups.

### 16.5 Subscriptions

**Subscriptions** charge a player monthly for an ongoing benefit, and renew until cancelled. Facts from the Subscriptions documentation that shape the design:

- A subscription is created in the Creator Hub and has an id. Each experience can have up to 50 subscriptions.
- Prices are set from a list of local-currency price points ($2.99, $4.99, $7.99, $9.99 and $14.99 in the documentation as of December 2026), and players can pay with local currency or Robux. Revenue sharing differs by how the player paid; read the current terms before planning revenue.
- `MarketplaceService:GetUserSubscriptionStatusAsync(player, subscriptionId)` returns a table whose `IsSubscribed` field says whether the player currently has the subscription.
- `MarketplaceService:PromptSubscriptionPurchase(player, subscriptionId)` shows the purchase prompt.
- `Players.UserSubscriptionStatusChanged` fires on the server when a player in the server subscribes or their subscription status changes, so perks can be granted or removed without a rejoin.

Rift Raiders' **Rift Pass** subscription gives one extra loadout slot, a monthly cosmetic and a daily crystal bonus. The server checks status when a player joins and when the event fires, and caches it on the profile's session data (never in saved data, since Roblox is the source of truth):

```luau
--!strict
-- ServerScriptService/Server/Services/Subscription/SubscriptionService (Studio)
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")

local RIFT_PASS = "EXP-0000000000000000000" -- replace with your subscription id

local SubscriptionService = { name = "SubscriptionService", dependencies = {} }
local active: { [Player]: boolean } = {}

local function refresh(player: Player)
	local ok, status = pcall(function()
		return MarketplaceService:GetUserSubscriptionStatusAsync(player, RIFT_PASS)
	end)
	if ok then
		active[player] = status.IsSubscribed
	else
		-- Keep the previous answer on failure; try again on the next event.
		warn("subscription status failed: " .. tostring(status))
	end
end

function SubscriptionService:start()
	Players.PlayerAdded:Connect(refresh)
	for _, player in Players:GetPlayers() do
		task.spawn(refresh, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		active[player] = nil
	end)
	Players.UserSubscriptionStatusChanged:Connect(function(player, subscriptionId)
		if subscriptionId == RIFT_PASS then
			refresh(player)
		end
	end)
end

function SubscriptionService:hasRiftPass(player: Player): boolean
	return active[player] == true
end

return SubscriptionService
```

Design a subscription so that **lapsing is gentle**: the cosmetics a subscriber received stay theirs, while the ongoing perks (the daily bonus, the extra slot's use) pause. An extra loadout slot that deletes its contents when a subscription lapses feels like a penalty and leads to complaints and refunds; Rift Raiders keeps the slot's contents and only makes it read-only.

### 16.6 Purchases at scale

The first book's receipt handler granted each purchase once by recording the purchase id in the player's profile. At scale, two more details matter:

- **Bound the history.** Keep the last few hundred purchase ids, not all of them forever, or the profile grows without limit. An unacknowledged receipt is retried the next time the player joins, so the ids that matter are recent ones; a list of a few hundred covers far more purchases than a player makes between sessions. The documentation does not state a retry deadline, so err on the generous side, and keep a separate, never-trimmed total of Robux spent per player for support questions.
- **Roblox does not keep a per-player history of developer product purchases for you.** The documentation says so directly: storing it is your responsibility, which is one more reason the purchase log lives in the profile and the audit log (Chapter 9).
- **Log purchases as economy sources** with `transactionType` `IAP` and the product as the SKU, and log the **ending balance after** granting. This is what lets the economy dashboard show how much of the coin supply was bought rather than earned.

### 16.7 Fair monetization

Most Roblox players are young. Rift Raiders follows the platform's rules and some of its own:

- **Paid random items** must show every possible outcome and its odds before purchase, and are restricted in some regions; check `PolicyService:GetPolicyInfoForPlayerAsync(player)` and its `ArePaidRandomItemsRestricted` field (the first book's Chapter 17). Rift Raiders sells no random items at all.
- **No pay-to-win in competitive modes.** Purchases buy cosmetics, convenience and more ways to play, never more damage in ranked rifts.
- **No dark patterns**: no fake countdown timers, no confusing currency conversions designed to hide real prices, no pressure messages after a failed rift ("Buy revive? Your squad is counting on you!").
- **Honest experiments.** A/B tests change layouts and offers, not the odds or value of something a player has already paid for.
- **Read the current rules.** Roblox's monetization, advertising and community standards change; the Creator Hub documentation is the reference, not this book.

These are not only ethics. Games that players trust keep them longer, and retention is worth more than a short-term lift from pressure tactics.

### 16.8 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Logging events from the client | They are never recorded, and clients can lie | Log from the server only |
| Exact numbers in custom fields | Hits the 8,000-combination limit | Coarse range labels |
| Negative amounts for sinks | Wrong totals | Always positive; flow type says the direction |
| No funnel session id for recurring funnels | Repeat visits merged into one | A new GUID per attempt |
| Only sinks that end | Inflation once players max out | A sink that scales and does not end |
| Stopping a test at the first significant day | Many false wins | Fix sample size and end date in advance |
| Counting events instead of players | One player dominates the result | Count by player |
| Subscription perks that destroy content on lapse | Complaints, refunds | Pause perks; keep what was given |

### Exercises

1. **Shop funnel.** Write a pure `ShopFunnel` that, given a player's shop actions (`open`, `view`, `select`, `confirm`, `purchased`, `close`), produces the funnel steps to log, with a new session id for each shop visit and no step logged twice in one visit. Test it with a visit that skips `select` and a player who opens the shop twice.
2. **Economy dashboard from logs.** Given a list of economy events (`{ flow, amount, transactionType }`), compute per-transaction-type totals and the overall sink-to-faucet ratio. Check it against `EconomySim` by making the simulation also produce events.
3. **The cost of peeking.** Simulate 400 A/A tests that check the p-value after every 500 players per group, up to 5,000, and stop at the first p < 0.05. Report the false-positive rate and compare it with checking once at the end.
4. **Revenue per player with uncertainty.** Average revenue per player is heavily skewed: most pay nothing, a few pay a lot. Write a bootstrap confidence interval for the mean (resample players with replacement 2,000 times) and run it on a simulated population where 3 percent of players spend.
5. **Tune the prestige sink.** Find the prestige base price and growth for which day-90 median balances stay within 20 percent of the day-45 median, using `EconomySim`. Report two settings that work and explain which you would choose.

## Chapter 17: Capstone: shipping Rift Raiders

Sixteen chapters built Rift Raiders one system at a time. This chapter puts them together: a map of what was built and where, the boot graph of every service, an end-to-end test that plays a whole rift without Studio, the release process from a merged pull request to every server running the new build, and the checklist the team goes through before a launch. It finishes with where to go next.

### 17.1 What was built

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

### 17.2 The boot graph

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

### 17.3 A whole rift in one test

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

### 17.4 The release process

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

### 17.5 Before launch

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

### 17.6 Where to go next

Rift Raiders is a foundation, not a finished game. Directions worth exploring from here:

- **Read the engine's own code where you can.** Luau is open source (github.com/luau-lang/luau); its RFCs explain why the language works the way it does, and reading the type solver's tests is the fastest way to understand its corners.
- **Study community libraries** used in large games: jecs for ECS, Zap and Blink for networking, React-lua and Fusion for UI, ProfileStore for data, Lune for scripting outside Roblox. Read their source as well as their documentation.
- **Follow the Creator Hub's release notes and the Developer Forum's announcements.** The platform changes every month: features in this book that were new in 2026, such as the server authority model and experience configs, will grow, and some details will change. Check the documentation before relying on a detail from any book, including this one.
- **Measure your own game.** Every number in this book was measured on one machine for one design. Your game's bottlenecks, economy and players will be different. The method carries over; the numbers do not.

### 17.7 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Only unit tests | Bugs between systems reach players | An end-to-end test of a whole session |
| End-to-end tests that depend on timing or real randomness | Flaky failures nobody trusts | Fixed seeds, fixed tick, fakes for time and storage |
| A service graph nobody can see | Hidden cycles, fragile boots | A manifest checked in CI |
| Publishing to production straight from a laptop | Unreproducible builds | Tagged builds from CI only |
| Testing in the production experience | Test data mixed with player data | A separate test experience |
| Launching every feature at once | Problems cannot be told apart | Flags and staged rollouts |
| No practised rollback | Panic during an incident | Rehearse republishing the previous build |

### Exercises

1. **Manifest drift check.** Write a function that takes the manifest and a table of the `dependencies` each service module declares, and reports services missing from either side and any dependency that differs. Test it with a manifest that has drifted in three ways.
2. **Smarter squad.** Change `RiftSim` so players follow the room graph (walking corridor by corridor towards the beacon room, clearing each room on the way) instead of walking straight to the nearest drone. Compare clear times over the same 20 seeds, and check the end-to-end assertions still hold.
3. **Moving drones and bandwidth.** Make woken drones wander inside their room when they have no target in range, and measure how the average delta size changes. Then apply interest management (Chapter 6) so each client only receives drones within 150 studs, and measure again.
4. **Crash in the middle.** Extend the reward test so the server crashes between `claim` and `save` (the claim happened in memory but was never saved). Show that the second server grants the reward, exactly once, when the rift service retries, and explain why that is the correct outcome.
5. **Release gate.** Write a pure function `gate(results)` that takes the results of the pipeline's steps (tests, smoke test, play test sign-off, flag defaults) and returns whether production publishing may proceed and, if not, every reason why. Test it with a run where the tests pass but a new flag defaults to on.

## Appendix A: Exercise solutions

Every exercise in the book has a worked solution here. Solutions marked as tested were run with the test framework from Chapter 4 on Luau 0.663; engine code is marked "Studio" and was not run.

### Chapter 1

**Exercise 1.1: Tagged state for a crate.** Each variant carries only its own fields. `tick` handles every variant, and `assertNever` makes the analyzer complain if a fifth variant is added later.

```luau
--!strict
type Sealed = { status: "sealed" }
type Opening = { status: "opening", finishesAt: number, openerId: number }
type Open = { status: "open", contents: { string } }
type Looted = { status: "looted" }
export type CrateState = Sealed | Opening | Open | Looted

local function assertNever(value: never): never
	error("unhandled crate state: " .. tostring(value))
end

local function rollContents(): { string }
	return { "scrap_metal", "med_kit" } -- replaced by the loot table in Chapter 14
end

local function tick(state: CrateState, now: number): CrateState
	if state.status == "sealed" or state.status == "open" or state.status == "looted" then
		return state
	elseif state.status == "opening" then
		if now >= state.finishesAt then
			return { status = "open", contents = rollContents() }
		end
		return state
	end
	return assertNever(state)
end
```

The first branch groups the three variants that do not change over time. Grouping is fine; what matters is that every variant appears in some branch before `assertNever`.

**Exercise 1.2: `Check.map`.** The function counts entries before checking any, so an oversized table is rejected cheaply, and builds the path from the key so errors name the entry. Runs in any Luau; tested below.

```luau
--!strict
-- Solutions to Exercises 1.2 and 1.3: Check.map and Check.union.
-- Runs in any Luau.
local Check = require("./Check")
type Checker<T> = Check.Checker<T>

local Extras = {}

function Extras.map<K, V>(keyChecker: Checker<K>, valueChecker: Checker<V>, maxCount: number): Checker<{ [K]: V }>
	return function(v, path)
		local base = path or "value"
		if type(v) ~= "table" then
			return false, base .. ": expected table, got " .. typeof(v)
		end
		local count = 0
		for _ in v do
			count += 1
			if count > maxCount then
				return false, base .. ": more than " .. maxCount .. " entries"
			end
		end
		local out = {}
		for key, value in v do
			local keyText = if type(key) == "string" then string.format("%q", key) else tostring(key)
			local entryPath = base .. "[" .. keyText .. "]"
			local okKey, k = keyChecker(key, entryPath .. " (key)")
			if not okKey then
				return false, k
			end
			local okValue, val = valueChecker(value, entryPath)
			if not okValue then
				return false, val
			end
			out[k] = val
		end
		return true, out
	end
end

function Extras.union(...: Checker<any>): Checker<any>
	local options = { ... }
	return function(v, path)
		local failures = {}
		for _, option in options do
			local ok, res = option(v, path)
			if ok then
				return true, res
			end
			table.insert(failures, res)
		end
		return false, "no option matched: " .. table.concat(failures, " | ")
	end
end

return Extras
```

**Exercise 1.3: `Check.union`.** Also in the listing above. It tries each option in order and returns the first success. When all fail, the message joins every failure, which is what you want in a log: you can see how close the value came to each shape. The tests:

```luau
local Spec = require("./Spec")
local Check = require("./Check")
local Extras = require("./sol/CheckExtras")
local all = require("./sol/ResultAll")
local Result = require("./Result")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

describe("Exercise 1.2 Check.map", function()
	local prices = Extras.map(Check.string(20), Check.integer(0, 10000), 3)
	it("accepts a valid dictionary", function()
		local ok, out = prices({ sword = 100, shield = 80 }, "prices")
		expect(ok).toBe(true)
		expect(out).toEqual({ sword = 100, shield = 80 })
	end)
	it("rejects a bad value with its path", function()
		local ok, msg = prices({ sword = -5 }, "prices")
		expect(ok).toBe(false)
		expect(msg).toBe('prices["sword"]: expected at least 0, got -5')
	end)
	it("rejects bad keys and too many entries", function()
		local ok, msg = prices({ [1] = 5 }, "prices")
		expect(ok).toBe(false)
		expect(msg).toBe("prices[1] (key): expected string, got number")
		ok, msg = prices({ a = 1, b = 2, c = 3, d = 4 }, "prices")
		expect(msg).toBe("prices: more than 3 entries")
	end)
end)

describe("Exercise 1.3 Check.union", function()
	local vec = Check.struct({ x = Check.number(), y = Check.number(), z = Check.number() })
	local message = Extras.union(
		Check.struct({ kind = Check.literal("move"), to = vec }),
		Check.struct({ kind = Check.literal("ping") })
	)
	it("accepts either shape", function()
		expect((message({ kind = "ping" }, "msg"))).toBe(true)
		expect((message({ kind = "move", to = { x = 1, y = 2, z = 3 } }, "msg"))).toBe(true)
	end)
	it("lists every failure when nothing matches", function()
		local ok, msg = message({ kind = "move" }, "msg")
		expect(ok).toBe(false)
		expect(msg).toBe("no option matched: msg.to: expected table, got nil | msg.kind: unexpected value move")
	end)
end)

describe("Exercise 1.5 Result.all", function()
	it("handles empty, all ok and a failure", function()
		expect(all({})).toEqual({ ok = true, value = {} })
		expect(all({ Result.ok(1), Result.ok(2) })).toEqual({ ok = true, value = { 1, 2 } })
		expect(all({ Result.ok(1), Result.err("bad"), Result.err("worse") })).toEqual({ ok = false, err = "bad" })
	end)
end)
Spec.run()
```

All six tests pass.

**Exercise 1.4: A typed event map.**

```luau
--!strict
type Events = {
	crateOpened: { crateId: string, openerId: number },
	playerExtracted: { userId: number, itemCount: number },
	riftCollapsed: { runId: string },
}

type Fire = <K>(event: K & keyof<Events>, payload: index<Events, K>) -> ()
```

With `(string, any)`, a misspelled event name such as `"crateOpend"` and a payload missing `openerId` both pass the analyzer and fail at runtime, possibly in a rarely used code path. With the typed signature, the analyzer rejects the unknown event name and checks the payload's shape against the event it names.

**Exercise 1.5: `Result.all`.** It stops at the first failure, so later results are never inspected. The empty array returns `ok` with an empty array, which is the natural identity for "all of nothing succeeded".

```luau
--!strict
-- Solution to Exercise 1.5. Runs in any Luau.
local Result = require("./Result")
type Result<T, E> = Result.Result<T, E>

local function all<T, E>(results: { Result<T, E> }): Result<{ T }, E>
	local values = table.create(#results)
	for i, r in results do
		if not r.ok then
			return r
		end
		values[i] = r.value
	end
	return { ok = true, value = values }
end

return all
```

The three cases are in the test file above and pass.

### Chapter 2

Exercises 2.1, 2.2, 2.4 and 2.5 were run; their tests are at the end of this section and all pass.

**Exercise 2.1: Optional dependencies.** Three changes to `Loader`: the type gains `optionalDependencies`; `sort` treats an optional dependency as an ordering constraint only if that service exists, so a missing one is not an error; and `boot` injects each optional dependency from `instances`, which holds only services whose `init` succeeded, so a failed or missing one arrives as `nil` and never causes a skip. The full module, which also contains the answer to Exercise 2.2:

```luau
--!strict
-- Loader2: the Loader with optional dependencies and init timing
-- (solutions to Exercises 2.1 and 2.2).
-- Loader: starts services in dependency order with two phases.
-- Phase 1 (init) runs in order and must not yield. Phase 2 (start) runs
-- each service in its own thread, so one slow start does not block others.
-- Runs in any Luau.

export type Service = {
	name: string,
	dependencies: { string }?,
	optionalDependencies: { string }?,
	init: ((self: any, deps: { [string]: any }) -> ())?,
	start: ((self: any) -> ())?,
}

export type LoadReport = {
	order: { string },
	failed: { [string]: string },
	initTimes: { [string]: number },
}

local Loader = {}

-- Returns the services in an order where each comes after its dependencies.
-- Errors with the cycle path if there is a cycle, or names a missing dependency.
function Loader.sort(services: { Service }): { Service }
	local byName: { [string]: Service } = {}
	for _, s in services do
		assert(byName[s.name] == nil, "duplicate service " .. s.name)
		byName[s.name] = s
	end

	local order: { Service } = {}
	local state: { [string]: "visiting" | "done" } = {}
	local stack: { string } = {}

	local function visit(name: string)
		if state[name] == "done" then
			return
		end
		if state[name] == "visiting" then
			local start = table.find(stack, name) :: number
			local cycle = table.move(stack, start, #stack, 1, {})
			table.insert(cycle, name)
			error("dependency cycle: " .. table.concat(cycle, " -> "), 0)
		end
		local service = byName[name]
		if not service then
			error("missing dependency: " .. name .. " (needed by " .. (stack[#stack] or "?") .. ")", 0)
		end
		state[name] = "visiting"
		table.insert(stack, name)
		local deps = table.clone(service.dependencies or {})
		for _, opt in service.optionalDependencies or {} do
			if byName[opt] then
				table.insert(deps, opt)
			end
		end
		table.sort(deps)
		for _, dep in deps do
			visit(dep)
		end
		table.remove(stack)
		state[name] = "done"
		table.insert(order, service)
	end

	-- Visit in name order so the result does not depend on table iteration order.
	local names = {}
	for name in byName do
		table.insert(names, name)
	end
	table.sort(names)
	for _, name in names do
		visit(name)
	end
	return order
end

-- Runs init in dependency order, then start for each service whose init
-- and dependencies succeeded. A failed service is reported, not fatal, and
-- services that depend on it are skipped.
-- spawn defaults to task.spawn in Roblox; tests pass a synchronous version.
function Loader.boot(services: { Service }, spawn: ((() -> ()) -> ())?, clock: (() -> number)?): LoadReport
	local ordered = Loader.sort(services)
	local report: LoadReport = { order = {}, failed = {}, initTimes = {} }
	local now = clock or os.clock
	local instances: { [string]: Service } = {}
	local run = spawn or (task :: any).spawn

	for _, service in ordered do
		local deps: { [string]: any } = {}
		local blockedBy: string? = nil
		for _, depName in service.dependencies or {} do
			if report.failed[depName] then
				blockedBy = depName
				break
			end
			deps[depName] = instances[depName]
		end
		for _, optName in service.optionalDependencies or {} do
			deps[optName] = instances[optName] -- nil if missing or failed
		end
		if blockedBy then
			report.failed[service.name] = "skipped: dependency " .. blockedBy .. " failed"
			continue
		end
		if service.init then
			local started = now()
			local ok, err = pcall(service.init, service, deps)
			report.initTimes[service.name] = now() - started
			if not ok then
				report.failed[service.name] = "init failed: " .. tostring(err)
				continue
			end
		end
		instances[service.name] = service
		table.insert(report.order, service.name)
	end

	for _, name in report.order do
		local service = instances[name]
		if service.start then
			run(function()
				local ok, err = pcall(service.start :: any, service)
				if not ok then
					report.failed[name] = "start failed: " .. tostring(err)
				end
			end)
		end
	end
	return report
end

return Loader
```

**Exercise 2.2: Boot timing.** In the same listing, `boot` takes an optional `clock` (defaulting to `os.clock`), reads it before and after each `init`, and stores the difference in `report.initTimes`. Services without `init` get no entry, which the test checks. In a live server, log any `init` that takes more than a few milliseconds: `init` must not yield, so a slow one is doing too much work up front.

**Exercise 2.3: Find the cycle.** `Loader.sort` visits names in alphabetical order: `Audit` first. Visiting `Audit` visits `Shop`, which visits `Wallet`, then `Ledger`, which depends on `Audit`, still marked as visiting. The path from `Audit` is cut out and reported:

```text
dependency cycle: Audit -> Shop -> Wallet -> Ledger -> Audit
```

`Quest` is never reached, because the error stops the sort. The test in the file below confirms the exact message.

The likely culprit is `Audit -> Shop`: an audit log should record what the shop did, not call it. Make `Shop` fire a typed `purchased` signal, and have `Audit` listen to it. The dependency now points `Audit -> Shop` only for the subscription, but `Shop` no longer needs anything from `Audit`, and `Ledger` no longer needs `Audit` either if the ledger also emits an event that `Audit` listens to. The chain becomes `Shop -> Wallet -> Ledger`, with `Audit` depending on `Shop` and `Ledger` from the outside. The rule of thumb: a logging, analytics or audit service should be a listener, never a dependency of the thing it observes.

**Exercise 2.4: Scope timeouts.** The scheduler is injected so the test can fire it by hand; in Roblox it wraps `task.delay` and `task.cancel`, as the comment shows. The cleanup function cancels only if the delay has not fired, and the delayed function checks `isClosed` as a second guard, in case cancellation races with firing.

```luau
--!strict
-- Solution to Exercise 2.4: Scope:delay with cancellation.
-- The scheduler is injected: schedule(seconds, fn) returns a cancel function.
-- In Roblox, pass: function(t, fn) local th = task.delay(t, fn) return function() task.cancel(th) end end
-- Runs in any Luau.
local Scope = require("./Scope")

local function delay(scope: Scope.Scope, schedule: (number, () -> ()) -> () -> (), seconds: number, fn: () -> ())
	local fired = false
	local cancel = schedule(seconds, function()
		if scope:isClosed() then
			return
		end
		fired = true
		fn()
	end)
	scope:add(function()
		if not fired then
			cancel()
		end
	end)
end

return delay
```

**Exercise 2.5: Data validation.** The function sorts item keys so problems are reported in a stable order, then checks each loot entry. It returns every problem, not just the first, so a CI run shows the whole list at once.

```luau
--!strict
-- Solution to Exercise 2.5: cross-checks item definitions and loot tables.
-- Runs in any Luau.
type ItemDef = { id: string }
type LootEntry = { table: string, itemId: string, weight: number }

local function validate(items: { [string]: ItemDef }, loot: { LootEntry }): { string }
	local problems = {}
	local keys = {}
	for key in items do
		table.insert(keys, key)
	end
	table.sort(keys)
	for _, key in keys do
		if items[key].id ~= key then
			table.insert(problems, `item {key} has id {items[key].id}`)
		end
	end
	for i, entry in loot do
		if items[entry.itemId] == nil then
			table.insert(problems, `loot table {entry.table} entry {i} names unknown item {entry.itemId}`)
		end
	end
	return problems
end

return validate
```

The tests for this chapter's solutions:

```luau
local Spec = require("./Spec")
local Loader = require("./Loader")
local Loader2 = require("./sol/Loader2")
local Scope = require("./Scope")
local delay = require("./sol/ScopeDelay")
local validate = require("./sol/ValidateData")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect
local function sync(f) f() end

describe("Exercise 2.1 optional dependencies", function()
	it("starts a service whose optional dependency failed", function()
		local analytics = { name = "TelemetryService" }
		function analytics:init() error("no network", 0) end
		local seen = "unset"
		local quest = { name = "QuestService", optionalDependencies = { "TelemetryService", "Missing" } }
		function quest:init(deps) seen = if deps.TelemetryService == nil then "nil" else "present" end
		local report = Loader2.boot({ analytics, quest }, sync)
		expect(report.order).toEqual({ "QuestService" })
		expect(seen).toBe("nil")
	end)
	it("orders a healthy optional dependency first", function()
		local log = {}
		local a = { name = "Zeta" }
		function a:init() table.insert(log, "Zeta") end
		local b = { name = "Alpha", optionalDependencies = { "Zeta" } }
		function b:init(deps) table.insert(log, "Alpha sees " .. tostring(deps.Zeta ~= nil)) end
		Loader2.boot({ a, b }, sync)
		expect(log).toEqual({ "Zeta", "Alpha sees true" })
	end)
end)

describe("Exercise 2.2 init timing", function()
	it("records time per init with a fake clock", function()
		local t = 0
		local function clock() t += 0.005 return t end
		local report = Loader2.boot({ { name = "A", init = function() end }, { name = "B" } }, sync, clock)
		expect(report.initTimes.A).toBeNear(0.005)
		expect(report.initTimes.B).toBeNil()
	end)
end)

describe("Exercise 2.3 the cycle message", function()
	it("matches the worked answer", function()
		expect(function()
			Loader.sort({
				{ name = "Shop", dependencies = { "Wallet" } },
				{ name = "Wallet", dependencies = { "Ledger" } },
				{ name = "Ledger", dependencies = { "Audit" } },
				{ name = "Audit", dependencies = { "Shop" } },
				{ name = "Quest", dependencies = { "Shop" } },
			})
		end).toThrow("dependency cycle: Audit -> Shop -> Wallet -> Ledger -> Audit")
	end)
end)

describe("Exercise 2.4 Scope delay", function()
	local pending
	local function schedule(_, fn)
		pending = fn
		return function() pending = nil end
	end
	it("cancels when the scope closes first", function()
		local s = Scope.new()
		local ran = false
		delay(s, schedule, 3, function() ran = true end)
		s:close()
		expect(pending).toBeNil()
		expect(ran).toBe(false)
	end)
	it("runs when the delay fires first, and close is then harmless", function()
		local s = Scope.new()
		local ran = 0
		delay(s, schedule, 3, function() ran += 1 end)
		pending()
		s:close()
		expect(ran).toBe(1)
	end)
end)

describe("Exercise 2.5 data validation", function()
	it("finds both deliberate mistakes", function()
		local items = {
			scrap_metal = { id = "scrap_metal" },
			pulse_rifle = { id = "pulse_rifel" },
		}
		local loot = {
			{ table = "drone_basic", itemId = "scrap_metal", weight = 10 },
			{ table = "drone_basic", itemId = "plasma_core", weight = 1 },
		}
		expect(validate(items, loot)).toEqual({
			"item pulse_rifle has id pulse_rifel",
			"loot table drone_basic entry 2 names unknown item plasma_core",
		})
	end)
end)
Spec.run()
```

### Chapter 3

**Exercise 3.1: Project file.** Inside `ReplicatedStorage/Shared`, the `Net` folder maps to disk, and the remotes are defined in a model file in that folder:

```json
{
	"ReplicatedStorage": {
		"Shared": {
			"$path": "src/shared",
			"Net": { "$path": "src/shared/Net" }
		}
	}
}
```

Because `src/shared` already contains `src/shared/Net`, the explicit `Net` entry is only needed if `Net` lives elsewhere; with the layout in Section 2.3 the first `$path` alone is enough. The file `src/shared/Net/Remotes.model.json`:

```json
{
	"className": "Folder",
	"children": [
		{ "name": "Fire", "className": "RemoteEvent" },
		{ "name": "Reload", "className": "RemoteEvent" },
		{ "name": "Aim", "className": "UnreliableRemoteEvent" }
	]
}
```

Defining remotes in a file, rather than creating them from a script at run time, means they exist before any script runs, so neither side needs `WaitForChild` loops for them, and a code review shows every remote the game exposes.

**Exercise 3.2: Version stamping.** A shell step in CI, before `rojo build`:

```bash
cat > src/shared/Version.luau <<EOF
return table.freeze({ commit = "${GITHUB_SHA}", builtAt = $(date +%s) })
EOF
```

`GITHUB_SHA` is set by GitHub Actions to the full 40-character commit hash. The test validates the shape with a small checker, so a broken stamp fails CI instead of shipping:

```luau
--!strict
-- Solution to Exercise 3.2: checks the generated Version module.
-- Runs in any Luau.
local function isValidVersion(v: any): (boolean, string?)
	if type(v) ~= "table" then
		return false, "Version must return a table"
	end
	if type(v.commit) ~= "string" or #v.commit ~= 40 or v.commit:match("^[0-9a-f]+$") == nil then
		return false, "commit must be 40 lowercase hex characters"
	end
	if type(v.builtAt) ~= "number" or v.builtAt < 1600000000 or v.builtAt % 1 ~= 0 then
		return false, "builtAt must be a whole Unix time in seconds"
	end
	return true, nil
end
return isValidVersion
```

```luau
local Spec = require("./Spec")
local isValidVersion = require("./sol/VersionCheck")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect
describe("Exercise 3.2 version stamp", function()
	it("accepts a real-looking stamp", function()
		expect((isValidVersion({ commit = string.rep("a1", 20), builtAt = 1797900000 }))).toBe(true)
	end)
	it("rejects short, uppercase or missing commits", function()
		expect((isValidVersion({ commit = "abc", builtAt = 1797900000 }))).toBe(false)
		expect((isValidVersion({ commit = string.rep("A1", 20), builtAt = 1797900000 }))).toBe(false)
		local ok, msg = isValidVersion({ builtAt = 1797900000 })
		expect(msg).toBe("commit must be 40 lowercase hex characters")
	end)
	it("rejects a time in milliseconds", function()
		local _, msg = isValidVersion({ commit = string.rep("0", 40), builtAt = 1797900000.5 })
		expect(msg).toBe("builtAt must be a whole Unix time in seconds")
	end)
end)
Spec.run()
```

The three tests pass. The `builtAt` check catches a common slip: writing milliseconds or a fractional time.

**Exercise 3.3: CI order.** Against. The order should minimise the time to the first failure across all pull requests, not maximise what one step catches. Formatting fails often and costs 40 seconds; type-checking costs 3 minutes plus the 2-minute install it depends on, so running it first makes every formatting mistake cost five minutes instead of forty seconds. Cheap, frequently failing checks go first; expensive checks run only on code that passed them.

**Exercise 3.4: Two places, two data stores.** Data stores belong to an experience, so a test place in a separate test experience reads and writes its own stores: a bug in a migration or a trade on the test build cannot corrupt a real player's inventory. Between the test and live builds, the `Version.luau` stamp differs (it records the build each was made from, and should also record which environment it targets), and the place ID used by the publish step differs. Any IDs baked into code, such as developer product IDs or badge IDs, also differ, because they belong to a specific experience; keep them in a per-environment module chosen at build time.

**Exercise 3.5: Poll the publish operation.**

```bash
wait_for_operation() {
  local path="$1" # e.g. operations/abc123 from the publish response
  local deadline=$(( $(date +%s) + 120 ))
  while [ "$(date +%s)" -lt "$deadline" ]; do
    local body
    body=$(curl --silent --fail "https://apis.roblox.com/assets/v1/${path}" \
      --header "x-api-key: ${ROBLOX_API_KEY}") || { echo "poll request failed"; return 1; }
    if [ "$(echo "$body" | jq -r '.done // false')" = "true" ]; then
      if echo "$body" | jq -e '.error' > /dev/null; then
        echo "publish failed: $(echo "$body" | jq -c '.error')"
        return 1
      fi
      echo "publish finished"
      return 0
    fi
    sleep 5
  done
  echo "publish did not finish within 2 minutes"
  return 1
}

path=$(curl --silent --fail --location --request PATCH \
  "https://apis.roblox.com/assets/v1/assets/${PLACE_ID}" \
  --header "x-api-key: ${ROBLOX_API_KEY}" \
  --form 'request={"assetId": '"${PLACE_ID}"', "assetType": "Place", "published": true}' \
  --form "fileContent=@RiftRaiders.rbxl;type=application/octet-stream" | jq -r '.path')
wait_for_operation "$path"
```

`jq -e '.error'` exits with success only if an `error` field exists and is not null, so the function fails the job on any reported error. The script was not run against the live API while this book was written; check the response fields against the Open Cloud page listed in Appendix C.

### Chapter 4

All five exercises were run; the tests are at the end of this section and pass.

**Exercise 4.1: `toContain`.** Rather than edit `Spec`, the solution is a standalone function that reuses `Spec.deepEqual`, so it compares tables by contents. Raising the error at level 2 makes the failure point at the test line.

```luau
--!strict
-- Solution to Exercise 4.1: a toContain matcher, added on top of Spec.
-- Runs in any Luau.
local Spec = require("./Spec")

local function expectContain(list: { any }, value: any)
	for _, item in list do
		if Spec.deepEqual(item, value) then
			return
		end
	end
	error(`expected the list of {#list} items to contain {tostring(value)}`, 2)
end

return expectContain
```

To add it to `Spec` itself, put the same loop inside `Spec.expect` as `function m.toContain(value)`, using `fail` for the message.

**Exercise 4.2: A generator for strings.** Shrinking tries shorter strings first, because length is usually what matters, and only then simplifies characters towards the first letter of the alphabet:

```luau
--!strict
-- Solution to Exercise 4.2: a string generator with shrinking.
-- Runs in any Luau.
local Property = require("./Property")

local function genString(alphabet: string, maxLength: number): Property.Gen<string>
	return {
		generate = function(rng, size)
			local length = rng:int(0, math.min(maxLength, size))
			local chars = table.create(length)
			for i = 1, length do
				local at = rng:int(1, #alphabet)
				chars[i] = alphabet:sub(at, at)
			end
			return table.concat(chars)
		end,
		shrink = function(s)
			local out = {}
			-- Shorter first: drop each character in turn.
			for i = 1, #s do
				table.insert(out, s:sub(1, i - 1) .. s:sub(i + 1))
			end
			-- Then replace each character with the first letter of the alphabet.
			local first = alphabet:sub(1, 1)
			for i = 1, #s do
				if s:sub(i, i) ~= first then
					table.insert(out, s:sub(1, i - 1) .. first .. s:sub(i + 1))
				end
			end
			return out
		end,
	}
end

return genString
```

The property compares `Check.string(20)`'s verdict with the length rule for 1,000 generated strings of up to 40 letters. A second test shows shrinking: a property that fails for strings of length 5 or more shrinks to `"aaaaa"`, five copies of the first letter.

**Exercise 4.3: Round-trip property.** The property is simply `decode(encode(list))` equals `list`.

```luau
--!strict
-- Exercise 4.3: a buggy list codec and a fixed one.
-- Runs in any Luau.
local ListCodec = {}

function ListCodec.encode(list: { number }): string
	local parts = table.create(#list)
	for i, n in list do
		parts[i] = tostring(n)
	end
	return table.concat(parts, ",")
end

-- BUGGY: the pattern "%d+" matches digits only, so the minus sign of a
-- negative number is silently dropped.
function ListCodec.decodeBuggy(s: string): { number }
	local out = {}
	for digits in string.gmatch(s, "%d+") do
		table.insert(out, tonumber(digits) :: number)
	end
	return out
end

function ListCodec.decode(s: string): { number }
	if s == "" then
		return {}
	end
	local out = {}
	for _, piece in string.split(s, ",") do
		local n = tonumber(piece)
		assert(n, "bad number: " .. piece)
		table.insert(out, n)
	end
	return out
end

return ListCodec
```

Run against the buggy decoder, the property fails and shrinks to `{ -1 }`: the smallest list containing a negative number, because `%d+` matches the digits and skips the minus sign, so `-1` decodes as `1`. The fix splits on commas and parses each piece with `tonumber`, handling the empty string separately because splitting `""` gives one empty piece. The fixed codec survives 2,000 generated lists.

**Exercise 4.4: Shrinking towards a range.** `Gen.int` shrinks towards `math.clamp(0, min, max)`: the value closest to zero that is inside the range. For `[5, 50]` that is 5, because 0 is outside the range and generating it would produce an invalid input. For "n < 20", every value from 20 upwards fails. Shrinking first tries the target, 5, which passes, so it is rejected; then halfway between the target and the current value, then one step towards the target. Each accepted candidate is smaller and still failing, until 20 is reached: its candidates 5, 12 and 19 all pass, so 20 is the smallest failing value, and the test confirms it.

**Exercise 4.5: Fake clock in a cooldown.** The cooldown compares `now < readyAt`, so at exactly 2 seconds, `2 < 2` is false and the cooldown is ready. The test uses a fake clock with a `set` function, so each check is at an exact time.

```luau
local Spec = require("./Spec")
local Property = require("./Property")
local Check = require("./Check")
local expectContain = require("./sol/SpecContain")
local genString = require("./sol/GenString")
local ListCodec = require("./sol/ListCodec")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect
local Gen = Property.Gen

describe("Exercise 4.1 toContain", function()
	it("finds a deep-equal element", function()
		expectContain({ { id = 1 }, { id = 2 } }, { id = 2 })
	end)
	it("fails with a clear message", function()
		expect(function() expectContain({ 1, 2 }, 3) end).toThrow("expected the list of 2 items to contain 3")
	end)
end)

describe("Exercise 4.2 strings", function()
	local letters = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
	it("Check.string(20) accepts exactly the strings of length 20 or less", function()
		local check20 = Check.string(20)
		local report = Property.check(genString(letters, 40), function(s)
			local ok = check20(s)
			return ok == (#s <= 20)
		end, 1000, 3)
		expect(report.ok).toBe(true)
	end)
	it("shrinks a failing string to its simplest form", function()
		local report = Property.check(genString(letters, 40), function(s) return #s < 5 end, 500, 3)
		expect(report.counterexample).toBe("aaaaa")
	end)
end)

describe("Exercise 4.3 round trip", function()
	local lists = Gen.array(Gen.int(-1000, 1000), 8)
	it("finds the bug in the buggy decoder", function()
		local report = Property.check(lists, function(list)
			return Spec.deepEqual(ListCodec.decodeBuggy(ListCodec.encode(list)), list)
		end, 200, 5)
		expect(report.ok).toBe(false)
		expect(report.counterexample).toEqual({ -1 })
	end)
	it("the fixed decoder round-trips 2,000 lists", function()
		local report = Property.check(lists, function(list)
			return Spec.deepEqual(ListCodec.decode(ListCodec.encode(list)), list)
		end, 2000, 5)
		expect(report.ok).toBe(true)
	end)
end)

describe("Exercise 4.4 shrinking inside a range", function()
	it("shrinks n < 20 on [5, 50] to exactly 20", function()
		local report = Property.check(Gen.int(5, 50), function(n) return n < 20 end, 200, 9)
		expect(report.counterexample).toBe(20)
	end)
end)

describe("Exercise 4.5 cooldown with a fake clock", function()
	local Cooldown = {}
	Cooldown.__index = Cooldown
	function Cooldown.new(d) return setmetatable({ duration = d, readyAt = 0 }, Cooldown) end
	function Cooldown:tryUse(now)
		if now < self.readyAt then return false end
		self.readyAt = now + self.duration
		return true
	end
	local function fakeClock() local t = 0 return { now = function() return t end, set = function(v) t = v end } end
	it("is ready at 0, not at 1.99, ready again at 2", function()
		local clock = fakeClock()
		local cd = Cooldown.new(2)
		expect(cd:tryUse(clock.now())).toBe(true)
		clock.set(1.99)
		expect(cd:tryUse(clock.now())).toBe(false)
		clock.set(2)
		expect(cd:tryUse(clock.now())).toBe(true)
	end)
end)
Spec.run()
```

### Chapter 5

Exercises 5.1 to 5.4 were run as tests, and Exercise 5.5 as a benchmark. All tests pass.

**Exercise 5.1: A status effect.** `burn` queries `Burning` and `Health` together, so it works on anything with both, whatever else the entity is. It clamps the last step to the seconds remaining, so a 3-second burn at 20 damage per second deals exactly 60, however the frames fall:

```luau
--!strict
-- Solutions to Exercises 5.1 to 5.3. Runs in any Luau.
local World = require("./World")

local Ch5 = {}

-- 5.1: damage over time on anything with Health.
function Ch5.burn(world: World.World, c: { Health: number, Burning: number, Dead: number }, dt: number)
	for e, burning, health in world:query(c.Burning, c.Health):without(c.Dead):iter() do
		local step = math.min(dt, burning.secondsLeft)
		world:set(e, c.Health, health - burning.damagePerSecond * step)
		local left = burning.secondsLeft - dt
		if left <= 0 then
			world:remove(e, c.Burning) -- safe: removing the current entity's component
		else
			world:set(e, c.Burning, { damagePerSecond = burning.damagePerSecond, secondsLeft = left })
		end
	end
end

-- 5.2: count matches without collecting them.
function Ch5.queryCount(world: World.World, ...: World.Component): number
	local n = 0
	for _ in world:query(...):iter() do
		n += 1
	end
	return n
end

-- 5.3: lifetimes decremented in place. Walking backwards keeps it safe even
-- though setting Dead never touches Lifetime's arrays anyway.
function Ch5.expireFast(world: World.World, c: { Lifetime: number, Dead: number }, dt: number)
	local life = world:view(c.Lifetime)
	local dense, values = life.dense, life.values
	for i = #dense, 1, -1 do
		local left = values[i] - dt
		values[i] = left
		if left <= 0 then
			world:set(dense[i], c.Dead, true)
		end
	end
end

return Ch5
```

`burn` stores a new table when the effect continues rather than editing the old one, because the table may be shared (two entities set from the same literal would otherwise burn down together). In a hot system you would store the two numbers in separate components instead.

**Exercise 5.2: Query count.** `queryCount` reuses the iterator and counts, so it allocates nothing per entity. Its test compares it with a hand count over 50 entities, a third of which burn: 16 match.

**Exercise 5.3: Hot lifetimes.** `expireFast` walks the `Lifetime` arrays directly and writes the new value into `values[i]`. Calling `world:set(e, c.Dead, true)` during the walk is safe because it appends to the `Dead` storage and never touches the arrays being walked. Calling `world:remove(e, c.Lifetime)` would swap the last `Lifetime` entry into slot `i`. Walking backwards, that entry has already been processed, so nothing is skipped, but walking forwards it would be skipped for one frame. Despawning, which removes `Lifetime` too, is left to the cleanup system, as Section 5.7 requires.

**Exercise 5.4: Generations overflow.** A Luau number represents every integer exactly up to 2^53. An id is `index + generation * 2^20`, so the largest exact generation is about 2^53 / 2^20 = 2^33, roughly 8.6 billion reuses of one slot. If a server reused one slot 1,000 times a second, it would take about 100 days to get there, and Roblox servers rarely live more than a few days. Rift Raiders does not need to worry. The test checks the arithmetic at the boundary.

```luau
local Spec = require("./Spec")
local World = require("./World")
local Ch5 = require("./sol/Ch5")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

local function setup()
	local w = World.new()
	local c = { Health = w:component("Health"), Burning = w:component("Burning"), Dead = w:component("Dead"),
		Lifetime = w:component("Lifetime"), Kind = w:component("Kind") }
	return w, c
end

describe("Exercise 5.1 burning", function()
	it("burns a drone to death and lets a crate survive", function()
		local w, c = setup()
		local drone, crate = w:entity(), w:entity()
		w:set(drone, c.Health, 30) w:set(drone, c.Kind, "drone")
		w:set(crate, c.Health, 200) w:set(crate, c.Kind, "crate")
		for _, e in { drone, crate } do
			w:set(e, c.Burning, { damagePerSecond = 20, secondsLeft = 3 })
		end
		for _ = 1, 240 do Ch5.burn(w, c, 1 / 60) end -- 4 seconds
		expect(w:get(drone, c.Health)).toBeLessThan(0.001)
		expect(w:get(crate, c.Health)).toBeNear(140, 1e-6)
		expect(w:has(crate, c.Burning)).toBe(false)
	end)
end)

describe("Exercise 5.2 queryCount", function()
	it("agrees with counting through the iterator", function()
		local w, c = setup()
		for i = 1, 50 do
			local e = w:entity()
			w:set(e, c.Health, i)
			if i % 3 == 0 then w:set(e, c.Burning, {}) end
		end
		local byHand = 0
		for _ in w:query(c.Health, c.Burning):iter() do byHand += 1 end
		expect(Ch5.queryCount(w, c.Health, c.Burning)).toBe(byHand)
		expect(byHand).toBe(16)
	end)
end)

describe("Exercise 5.3 lifetimes in place", function()
	it("marks exactly the expired entities dead", function()
		local w, c = setup()
		local short, long = w:entity(), w:entity()
		w:set(short, c.Lifetime, 0.1)
		w:set(long, c.Lifetime, 1)
		for _ = 1, 12 do Ch5.expireFast(w, c, 1 / 60) end -- 0.2 s
		expect(w:has(short, c.Dead)).toBe(true)
		expect(w:has(long, c.Dead)).toBe(false)
		expect(w:get(long, c.Lifetime)).toBeNear(0.8, 1e-9)
	end)
end)

describe("Exercise 5.4 generation limit", function()
	it("ids stay exact integers up to 2^53", function()
		local maxGen = (2 ^ 53) // 0x100000
		expect(maxGen).toBe(2 ^ 33)
		local id = 0xFFFFF + (maxGen - 1) * 0x100000
		expect(id + 1 - 1).toBe(id)
		expect(id % 0x100000).toBe(0xFFFFF)
	end)
end)
Spec.run()
```

**Exercise 5.5: Benchmark it yourself.** The benchmark:

```luau
-- Exercise 5.5: method call versus plain function on the same objects.
local N, FRAMES, DT = 10000, 600, 1 / 60
local Drone = {}
Drone.__index = Drone
function Drone.new(i) return setmetatable({ pos = vector.create(i, 0, 0), vel = vector.create(1, 0, 0.5) }, Drone) end
function Drone:update(dt) self.pos += self.vel * dt end
local function update(d, dt) d.pos += d.vel * dt end
local drones = {}
for i = 1, N do drones[i] = Drone.new(i) end
local best = { math.huge, math.huge }
for _ = 1, 3 do
	local t0 = os.clock()
	for _ = 1, FRAMES do for i = 1, N do drones[i]:update(DT) end end
	best[1] = math.min(best[1], os.clock() - t0)
	t0 = os.clock()
	for _ = 1, FRAMES do for i = 1, N do update(drones[i], DT) end end
	best[2] = math.min(best[2], os.clock() - t0)
end
print(string.format("method %.3f s | plain function %.3f s", best[1], best[2]))
```

Best of three runs on the same machine as Section 5.6: the method version takes 0.239 s and the plain function 0.141 s, about 40 percent less. The difference is the method lookup: `drones[i]:update(DT)` must find `update`, which is not on the drone table itself, so the lookup falls through to the metatable's `__index` for every call. The plain function is an upvalue, found once. Luau caches method lookups well, which is why the gap is not larger, but in a loop that runs 10,000 times a frame, even a small per-call cost shows. The lesson is the same as the chapter's: in hot loops, remove work per element; elsewhere, write whatever is clearest.

### Chapter 6

Exercises 6.1 to 6.4 were run as tests and pass. The functions:

```luau
--!strict
-- Solutions to Exercises 6.1 to 6.4. Runs in any Luau.
local Ch6 = {}

-- 6.1: three flag bits in the low bits, a 5-bit state in the high bits.
function Ch6.packFlags(flags: number, state: number): number
	assert(flags >= 0 and flags < 8 and state >= 0 and state < 32, "out of range")
	return bit32.bor(flags, bit32.lshift(state, 3))
end

function Ch6.unpackFlags(byte: number): (number, number)
	return bit32.band(byte, 7), bit32.rshift(byte, 3)
end

-- 6.2: wrap-around comparison for 16-bit sequences in [0, 65534].
local MOD = 0xFFFF
function Ch6.isNewer(a: number, b: number): boolean
	local diff = (a - b) % MOD
	return diff > 0 and diff < MOD // 2
end

-- 6.3: yaw in one byte. 256 steps of 360/256 = 1.40625 degrees.
function Ch6.encodeYaw(degrees: number): number
	return math.floor((degrees % 360) / 360 * 256 + 0.5) % 256
end

function Ch6.decodeYaw(byte: number): number
	return byte / 256 * 360
end

-- Shortest-way interpolation between two headings, in degrees.
function Ch6.lerpYaw(a: number, b: number, t: number): number
	local delta = ((b - a + 540) % 360) - 180
	return (a + delta * t) % 360
end

-- 6.4: distance interest with hysteresis.
function Ch6.updateInterest(
	current: { [number]: true },
	positions: { [number]: vector },
	playerPos: vector,
	inner: number,
	outer: number
): { [number]: true }
	local out = {}
	for id, pos in positions do
		local d = vector.magnitude(pos - playerPos)
		if d <= inner or (current[id] and d <= outer) then
			out[id] = true
		end
	end
	return out
end

return Ch6
```

**Exercise 6.1: Bit-packed flags.** The three existing flags use values 1, 2 and 4, so they fit in the low three bits (0 to 7). Shifting the state left by 3 puts it in bits 3 to 7, which hold 0 to 31. `packFlags` combines them with `bit32.bor`; `unpackFlags` masks the low bits with `band(byte, 7)` and shifts the rest back down. In `Snapshot.encode`, replace `Codec.u8(w, entry.flags)` with `Codec.u8(w, Ch6.packFlags(entry.flags, s.state))` and add a `FLAG_STATE` meaning "state changed" if the state should be part of the delta; since the byte is written for every changed entity anyway, sending the state in it costs nothing extra. The test packs all 256 combinations through a real buffer and gets them back.

**Exercise 6.2: Sequence comparison.** Sequences run from 0 to 65534 (65535 is reserved). The difference `(a - b) % 65535` is how far ahead `a` is, going forwards with wrap-around. If that distance is less than half the range, `a` is newer; otherwise `b` is. At the wrap point, `(2 - 65530) % 65535 = 7`, so 2 is newer, and `(65530 - 2) % 65535 = 65528`, more than half, so 65530 is not.

**Exercise 6.3: Yaw in one byte.** One byte has 256 values, so each step is 360 / 256 = 1.40625 degrees, and rounding to the nearest step errs by at most half of that, about 0.70 degrees. The test checks every tenth of a degree. Wrapping matters because the numbers 359 and 1 are far apart but the headings are 2 degrees apart. Plain interpolation from 359 to 1 would sweep through 180, spinning the drone the long way round. `lerpYaw` first computes the signed shortest difference, in the range -180 to 180, then interpolates by that.

**Exercise 6.4: Interest hysteresis.** An entity is visible if it is within the inner radius, or if it was visible and is still within the outer radius. The test places entity 1 at 280 studs: from an empty set it is not added, and from a set that contains it, it stays. Entity 3 at 400 studs is dropped in both cases.

```luau
local Spec = require("./Spec")
local Ch6 = require("./sol/Ch6")
local Codec = require("./Codec")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

describe("Exercise 6.1 bit-packed flags", function()
	it("round-trips every flags and state combination through one byte", function()
		for flags = 0, 7 do
			for state = 0, 31 do
				local byte = Ch6.packFlags(flags, state)
				expect(byte < 256).toBe(true)
				local w = Codec.writer()
				Codec.u8(w, byte)
				local f, s = Ch6.unpackFlags(Codec.readU8(Codec.reader(Codec.finish(w))))
				expect(f).toBe(flags)
				expect(s).toBe(state)
			end
		end
	end)
end)

describe("Exercise 6.2 sequence comparison", function()
	it("handles the wrap point", function()
		expect(Ch6.isNewer(2, 65530)).toBe(true)
		expect(Ch6.isNewer(65530, 2)).toBe(false)
		expect(Ch6.isNewer(5, 5)).toBe(false)
		expect(Ch6.isNewer(100, 99)).toBe(true)
	end)
end)

describe("Exercise 6.3 yaw in one byte", function()
	it("errs by at most half a step", function()
		local worst = 0
		for tenths = 0, 3599 do
			local deg = tenths / 10
			local back = Ch6.decodeYaw(Ch6.encodeYaw(deg))
			local err = math.abs(((back - deg + 540) % 360) - 180)
			worst = math.max(worst, err)
		end
		expect(worst <= 360 / 256 / 2 + 1e-9).toBe(true)
	end)
	it("interpolates the short way across 0", function()
		expect(Ch6.lerpYaw(359, 1, 0.5)).toBeNear(0, 1e-9)
		expect(Ch6.lerpYaw(10, 30, 0.5)).toBeNear(20, 1e-9)
	end)
end)

describe("Exercise 6.4 interest hysteresis", function()
	it("keeps an entity at 280 only if it was visible", function()
		local positions = { [1] = vector.create(280, 0, 0), [2] = vector.create(100, 0, 0), [3] = vector.create(400, 0, 0) }
		local fresh = Ch6.updateInterest({}, positions, vector.zero, 250, 300)
		expect(fresh).toEqual({ [2] = true })
		local kept = Ch6.updateInterest({ [1] = true, [3] = true }, positions, vector.zero, 250, 300)
		expect(kept).toEqual({ [1] = true, [2] = true })
	end)
end)
Spec.run()
```

**Exercise 6.5: Budget arithmetic.**

- Deltas: 250 bytes x 20 per second = 5,000 bytes per second.
- Full snapshots: 3,200 bytes / 30 seconds, about 107 bytes per second.
- Other traffic: 2,000 bytes per second.
- Total: about 7,100 bytes per second, roughly 7 kilobytes per second.

Deltas are 70 percent of the total, so they are where a change pays most. Halving the drone send rate from 20 to 10 per second cuts about 2.5 kilobytes per second, a third of the total; interpolation on the client (Chapter 8) hides the lower rate for drones, which move smoothly and predictably. Shrinking the deltas (sending positions only for drones whose movement changed direction, or reducing precision for distant drones) is the other lever. The full snapshots are almost irrelevant at this rate, which is a useful thing to know before spending a week optimising them.

### Chapter 7

All five exercises were run as tests and pass. The solution functions:

```luau
--!strict
-- Solutions to Exercises 7.1, 7.2, 7.3 and 7.5. Runs in any Luau.
local Ch7 = {}

-- 7.1: a vertical rule. A real jump can rise only so high above the last
-- ground the SERVER saw the player stand on (found by the server's own
-- downward raycast, never the client's claim). Falling is always allowed.
function Ch7.newVerticalRule(maxJumpHeight: number, slack: number)
	local groundY: number? = nil
	local rule = {}
	-- Returns the excess height (0 when legal).
	function rule.check(y: number, serverSeesGround: boolean): number
		if serverSeesGround or groundY == nil or y < groundY then
			groundY = y
			return 0
		end
		return math.max(0, y - groundY - maxJumpHeight - slack)
	end
	return rule
end

-- 7.2: minimum interval between shots, by claimed time.
function Ch7.newFireRateLimiter(minInterval: number, maxClaimAge: number)
	local lastClaim = -math.huge
	local limiter = {}
	function limiter.allow(claimed: number, now: number): (boolean, string?)
		if claimed > now + 0.05 or now - claimed > maxClaimAge then
			return false, "claimed time out of window"
		end
		if claimed < lastClaim then
			return false, "claimed time went backwards"
		end
		if claimed - lastClaim < minInterval then
			return false, "too fast"
		end
		lastClaim = claimed
		return true, nil
	end
	return limiter
end

-- 7.3: a history that never interpolates across a teleport.
local CAPACITY = 64
export type Sample = { t: number, pos: vector, teleport: boolean }
function Ch7.newHistory() return { samples = table.create(CAPACITY), head = 0, size = 0 } end
function Ch7.record(h, t: number, pos: vector, teleport: boolean?)
	h.head = h.head % CAPACITY + 1
	h.samples[h.head] = { t = t, pos = pos, teleport = teleport == true }
	h.size = math.min(h.size + 1, CAPACITY)
end
function Ch7.positionAt(h, t: number): vector?
	local newer: Sample? = nil
	for i = 0, h.size - 1 do
		local s: Sample = h.samples[(h.head - 1 - i) % CAPACITY + 1]
		if s.t <= t then
			if newer == nil then
				return if s.t == t then s.pos else nil
			end
			if newer.teleport then
				return s.pos -- the target was still at its old position until the jump
			end
			local span = newer.t - s.t
			return s.pos + (newer.pos - s.pos) * (if span > 0 then (t - s.t) / span else 0)
		end
		newer = s
	end
	return nil
end

-- 7.5: suspicion score from 0 to 100.
-- Each signal maps linearly from a "normal" value (0 points) to a "clearly
-- abnormal" value (full points); weights add up to 100.
local function scale(value: number, normal: number, abnormal: number): number
	return math.clamp((value - normal) / (abnormal - normal), 0, 1)
end

function Ch7.suspicion(headshotRatio: number, medianReactionMs: number, correctionsPerHour: number): number
	local aim = scale(headshotRatio, 0.40, 0.75) * 45 -- 40% is a strong honest player
	local reaction = scale(medianReactionMs, 200, 60) * 40 -- note: lower is more suspicious
	local movement = scale(correctionsPerHour, 2, 30) * 15
	return math.floor(aim + reaction + movement + 0.5)
end

return Ch7
```

**Exercise 7.1: Vertical check.** A speed limit on vertical movement does not work: a fly hack that rises at exactly jump speed would pass every check. What a real jump cannot do is keep rising, so the rule limits height above the last ground, not speed. Ground must come from the server's own downward raycast under the character, because a client that could claim "I am standing on ground" at every step would reset its own limit and fly forever. Falling below the last ground simply moves the reference down. In the test, a jump to 7.2 studs and a fall of 80 studs are both legal, and a fly hack that rises 5 studs per check is 12.3 studs over the limit after four checks.

**Exercise 7.2: Fire-rate limit with history.** Shots are compared by the time the client says it fired, not the time they arrived. On a jittery connection, two shots fired 100 milliseconds apart can arrive 70 milliseconds apart; limiting by arrival time would reject the honest second shot. A cheater can claim spaced-out times for shots fired together, but cannot gain from it: claims must move forwards, each must be at least the minimum interval after the last, and every claim must be within the rewind window of the server's clock. Over any stretch of time, the cheater can fire no faster than the limit allows, which is all the limiter promises.

**Exercise 7.3: Rewind with teleports.** Each sample records whether the target teleported to reach it. `positionAt` refuses to interpolate towards a teleport sample: before the jump, the target was still at its old position. The test teleports a target 1,000 studs and checks that halfway between the samples it is still at the start, not at 500 studs, where it never was.

**Exercise 7.4: Find the race.** The exploit: fire the craft remote twice in the same frame. Both calls see 3 scrap, both reach the yielding `addItem` before either removes scrap, and the player gets two platings for 3 scrap (and a negative scrap count, if nothing stops it). Two fixes:

- **Reorder**: remove the 3 scrap first, synchronously after the check, then add the plating. If adding fails, give the scrap back. No yield sits between the check and the change, so the second call sees 0 scrap and stops.
- **Mutex**: wrap the whole operation in `mutex:run(player.UserId, ...)`, so the second call waits until the first has finished.

The test does both, reordering inside the mutex, and two simultaneous crafts produce exactly one plating:

```luau
local Spec = require("./Spec")
local Ch7 = require("./sol/Ch7")
local KeyedMutex = require("./KeyedMutex")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect
local V = vector.create

describe("Exercise 7.1 vertical rule", function()
	it("allows a jump and a fall, flags flying", function()
		local rule = Ch7.newVerticalRule(7.2, 0.5)
		expect(rule.check(0, true)).toBe(0) -- standing
		expect(rule.check(4, false)).toBe(0) -- rising in a jump
		expect(rule.check(7.2, false)).toBe(0) -- top of the jump
		expect(rule.check(0, true)).toBe(0) -- landed
		expect(rule.check(-80, false)).toBe(0) -- fell off a cliff
		local fly = Ch7.newVerticalRule(7.2, 0.5)
		fly.check(0, true)
		local excess = 0
		for step = 1, 4 do excess = fly.check(step * 5, false) end
		expect(excess).toBeNear(20 - 7.7, 1e-9)
	end)
end)

describe("Exercise 7.2 fire rate by claimed time", function()
	it("accepts spaced claims and refuses fast, backwards or stale ones", function()
		local limiter = Ch7.newFireRateLimiter(0.1, 0.4)
		expect((limiter.allow(1.00, 1.05))).toBe(true)
		expect((limiter.allow(1.10, 1.12))).toBe(true) -- arrived 70 ms later, claimed 100 ms later: fine
		expect(select(2, limiter.allow(1.15, 1.16))).toBe("too fast")
		expect(select(2, limiter.allow(1.05, 1.2))).toBe("claimed time went backwards")
		expect(select(2, limiter.allow(0.5, 1.2))).toBe("claimed time out of window")
	end)
end)

describe("Exercise 7.3 rewind across a teleport", function()
	it("does not invent a midpoint", function()
		local h = Ch7.newHistory()
		Ch7.record(h, 0.0, V(0, 0, 0))
		Ch7.record(h, 0.1, V(1000, 0, 0), true)
		local pos = Ch7.positionAt(h, 0.05) :: vector
		expect(pos.x).toBe(0)
		expect((Ch7.positionAt(h, 0.1) :: vector).x).toBe(1000)
	end)
end)

describe("Exercise 7.4 the craft race, fixed with a mutex", function()
	it("crafts once from 3 scrap even when called twice at once", function()
		local m = KeyedMutex.new(function(co) coroutine.resume(co) end)
		local inv = { scrap = 3, plating = 0 }
		local paused = {}
		local function craft()
			m:run("p1", function()
				if inv.scrap < 3 then return end
				inv.scrap -= 3 -- reordered: take the cost first
				table.insert(paused, coroutine.running())
				coroutine.yield() -- the yielding addItem
				inv.plating += 1
			end)
		end
		local a, b = coroutine.create(craft), coroutine.create(craft)
		coroutine.resume(a)
		coroutine.resume(b)
		coroutine.resume(paused[1])
		expect(inv).toEqual({ scrap = 0, plating = 1 })
	end)
end)

describe("Exercise 7.5 suspicion score", function()
	it("scores a strong honest player low and an aimbot high", function()
		expect(Ch7.suspicion(0.45, 180, 1)).toBeLessThan(30)
		expect(Ch7.suspicion(0.80, 40, 1)).toBeGreaterThan(70)
	end)
end)
Spec.run()
```

**Exercise 7.5: Suspicion score.** Each signal is mapped linearly from a "normal" value, worth 0 points, to a "clearly abnormal" value, worth its full weight, and clamped. Weights: aim 45, reaction time 40, movement corrections 15, because aim and reaction time together are the signature of an aimbot, while corrections mostly measure connection quality. A strong honest player at 45 percent headshots and 180 milliseconds scores 12; 80 percent and 40 milliseconds scores 85. In a live game, the "normal" and "abnormal" anchors come from the measured distribution of your players, for example the 95th and 99.9th percentiles, not from guesses; these are illustrative.

### Chapter 8

All five exercises were run; the tests are at the end of this section and pass.

**Exercise 8.1: Adaptive redundancy.** The lab gained an `adaptive` option: each message carries every input still in the client's `pending` list (inputs the server has not confirmed), up to 10. On the same 30 percent loss run as Section 8.4, the server guessed **0** inputs instead of 533, and the client made **0** corrections instead of 8. The cost: at 200 ms round trip and 60 inputs per second, about 12 inputs are unconfirmed at any moment, so messages hit the cap of 10 inputs. Each input in Rift Raiders' real encoding is about 4 bytes (a 2-byte sequence delta, a byte per stick axis, dash in a spare bit), so 40 bytes per message, 2.4 kilobytes per second upstream. That is affordable, and far cheaper than rubber-banding. A refinement: send sequence numbers once, and the inputs as a run after it.

**Exercise 8.2: Visual smoothing.** The smoother holds an offset between the simulated position and where the character is drawn. A correction adds the jump to the offset (so the drawing does not move that frame); each frame, the offset decays exponentially, leaving about 5 percent after `decaySeconds`. If the total offset would exceed `snapDistance`, it snaps instead. Exponential decay is frame-rate independent because it multiplies by `exp(-dt / tau)`, which composes correctly however the frames are split.

```luau
--!strict
-- Solution to Exercise 8.2: visual smoothing of corrections.
-- Runs in any Luau.
local Smoother = {}
Smoother.__index = Smoother

type Fields = { decay: number, snap: number, current: vector }
export type Smoother = setmetatable<Fields, typeof(Smoother)>

function Smoother.new(decaySeconds: number, snapDistance: number): Smoother
	return setmetatable({ decay = decaySeconds, snap = snapDistance, current = vector.zero }, Smoother)
end

-- The simulation jumped from oldPos to newPos. Returns true if it snapped.
function Smoother.correct(self: Smoother, oldPos: vector, newPos: vector): boolean
	local jump = oldPos - newPos
	if vector.magnitude(jump + self.current) > self.snap then
		self.current = vector.zero
		return true
	end
	-- Draw at newPos + offset; the offset starts where the old drawing was.
	self.current += jump
	return false
end

-- Advances time and returns the offset to add to the simulated position.
-- Exponential decay with a time constant of decaySeconds / 3, so about 5%
-- of the offset is left after decaySeconds, whatever the frame rate.
function Smoother.offset(self: Smoother, dt: number): vector
	self.current *= math.exp(-dt * 3 / self.decay)
	if vector.magnitude(self.current) < 0.001 then
		self.current = vector.zero
	end
	return self.current
end

return Smoother
```

**Exercise 8.3: Interpolation delay.** Over one simulated minute, with 80 ms latency, up to 50 ms jitter and 5 percent loss, the number of frames (out of 3,600) where the render time had run past the newest snapshot:

| Delay | Frames extrapolated per minute |
| --- | --- |
| 50 ms | 2,233 |
| 100 ms | 105 |
| 150 ms | 9 |

At 50 ms the delay is shorter than the gap between snapshots plus jitter, so drones are extrapolated most of the time. 100 ms extrapolates about 3 percent of frames, each briefly; 150 ms almost never. Rift Raiders ships 100 ms: the 50 ms saved over 150 ms makes drones noticeably more current for aiming, and a few short extrapolations are invisible. On a game with more jitter, measure your players' real jitter and choose from that.

**Exercise 8.4: Speed exploit.** Without the cap, a client that holds back its inputs for a second and then sends all 60 at once has them all processed in one server tick: it moves 16 studs (a second of running) in a sixtieth of a second, a teleport every other check would have to catch. With a cap of 3 per tick, the burst is processed over 20 ticks, and the character moves at normal speed throughout. The cap must be above 1 (so a client that is legitimately behind can catch up after a lag spike) and small enough that catching up is not useful as an exploit.

**Exercise 8.5: Clock drift.** With a client clock running 0.01 percent fast, over 10 minutes the client's clock gains 60 ms on the server's. Because the estimate uses only the last 16 samples, it follows the drift: the worst error in the test was 1.1 ms. A window that kept all samples would average old offsets with new ones and lag behind. The window must be long enough to contain some fast samples (the estimate uses the fastest third), and short enough that drift within it is small: 16 samples at one per second is a good balance.

```luau
local Spec = require("./Spec")
local run = require("./PredictionLab")
local Smoother = require("./sol/Smoother")
local Interpolator = require("./Interpolator")
local NetSim = require("./NetSim")
local ClockSync = require("./ClockSync")
local Movement = require("./Movement")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect
local V = vector.create

describe("Exercise 8.1 adaptive redundancy", function()
	it("removes nearly all guesses at 30% loss", function()
		local fixed = run({ seconds = 20, latency = 0.1, jitter = 0.03, loss = 0.3, redundancy = 1, reconcile = true, seed = 3 })
		local adaptive = run({ seconds = 20, latency = 0.1, jitter = 0.03, loss = 0.3, redundancy = 1, adaptive = true, reconcile = true, seed = 3 })
		print(string.format("    fixed: guessed %d, corrections %d | adaptive: guessed %d, corrections %d",
			fixed.substituted, fixed.corrections, adaptive.substituted, adaptive.corrections))
		expect(adaptive.substituted).toBeLessThan(fixed.substituted / 20)
		expect(adaptive.finalError).toBeLessThan(1e-6)
	end)
end)

describe("Exercise 8.2 smoother", function()
	it("decays a small correction and snaps a large one", function()
		local s = Smoother.new(0.15, 4)
		expect(s:correct(V(1, 0, 0), V(0, 0, 0))).toBe(false)
		expect(s:offset(0).x).toBeNear(1, 1e-6)
		local after = 0
		for _ = 1, 9 do after = s:offset(1 / 60).x end -- 0.15 s
		expect(after).toBeLessThan(0.06)
		expect(s:correct(V(10, 0, 0), V(0, 0, 0))).toBe(true)
		expect(s:offset(1 / 60).x).toBe(0)
	end)
end)

describe("Exercise 8.3 interpolation delay", function()
	it("counts extrapolated frames for three delays", function()
		local results = {}
		for _, delay in { 0.05, 0.1, 0.15 } do
			local link = NetSim.new(0.08, 0.05, 0.05, 21)
			local interp = Interpolator.new(delay, 0.1)
			local extrapolated = 0
			for frame = 1, 60 * 60 do -- one minute
				local now = frame / 60
				if frame % 3 == 0 then link:send(now, { t = now, pos = V(now * 10, 0, 0) }) end
				for _, m in link:receive(now) do interp:push(m.t, m.pos) end
				-- The client renders on its estimate of server time: now (clocks synced here).
				local renderT = now - 0.08 - delay -- arrival latency is part of what the delay must cover
				local newest = interp.samples[#interp.samples]
				if newest and renderT > newest.t then extrapolated += 1 end
			end
			results[delay] = extrapolated
		end
		print(string.format("    extrapolated frames per minute: 50 ms %d, 100 ms %d, 150 ms %d", results[0.05], results[0.1], results[0.15]))
		expect(results[0.05] > results[0.1] and results[0.1] >= results[0.15]).toBe(true)
	end)
end)

describe("Exercise 8.4 speed exploit without a cap", function()
	it("a burst of 60 stored inputs moves a full second in one tick", function()
		local state = { pos = vector.zero, vel = V(16, 0, 0) }
		local function processBurst(cap)
			local s = state
			for i = 1, math.min(cap, 60) do
				s = Movement.step(s, { seq = i, moveX = 1, moveZ = 0, dash = false }, 1 / 60)
			end
			return s.pos.x
		end
		expect(processBurst(math.huge)).toBeNear(16, 1e-3) -- 16 studs in one server tick
		expect(processBurst(3)).toBeNear(0.8, 1e-3) -- capped: 3 steps
	end)
end)

describe("Exercise 8.5 clock drift", function()
	it("tracks a drifting clock with a short window", function()
		local sync = ClockSync.new(16)
		local drift = 1.0001 -- client clock runs 0.01% fast
		local worst = 0
		for second = 0, 600 do
			local trueServer = second + 500
			local clientNow = second * drift
			local rtt = 0.1 + (second % 7) * 0.03
			sync:addSample(clientNow - rtt, trueServer - rtt / 2, clientNow)
			if second > 20 then
				worst = math.max(worst, math.abs((sync:serverNow(clientNow) :: number) - trueServer))
			end
		end
		print(string.format("    worst error over 10 minutes: %.4f s", worst))
		expect(worst).toBeLessThan(0.01)
	end)
end)
Spec.run()
```

### Chapter 9

All five exercises were run; the tests are at the end of this section and pass. The solution functions:

```luau
--!strict
-- Solutions to Exercises 9.1, 9.2 and 9.5. Runs in any Luau.
local Ch9 = {}

-- 9.1: a grant that applies at most once, however often it is retried.
function Ch9.grantOnce(data: any, grantId: string, coins: number): boolean
	data.grants = data.grants or {}
	if data.grants[grantId] then
		return false
	end
	data.grants[grantId] = true
	data.coins += coins
	return true
end

-- 9.2: version 3 -> 4. coins becomes credits; each item carries its rarity.
function Ch9.makeStep4(catalogue: { [string]: { rarity: string } })
	return function(d: any): any
		local items = {}
		for id, defId in d.items do
			local def = catalogue[defId]
			items[id] = { def = defId, rarity = if def then def.rarity else "common" }
		end
		return {
			credits = d.coins,
			items = items,
			pending = d.pending,
			locked = d.locked,
			applied = d.applied,
		}
	end
end

-- 9.5: every item id held by more than one profile.
function Ch9.findDuplicates(profiles: { { key: string, items: { [string]: any } } }): { [string]: { string } }
	local holders: { [string]: { string } } = {}
	for _, p in profiles do
		for id in p.items do
			local list = holders[id]
			if list then
				table.insert(list, p.key)
			else
				holders[id] = { p.key }
			end
		end
	end
	local dupes = {}
	for id, keys in holders do
		if #keys > 1 then
			table.sort(keys)
			dupes[id] = keys
		end
	end
	return dupes
end

return Ch9
```

**Exercise 9.1: Idempotent grants.** `grantOnce` records the grant id in the same table it changes, so the record and the coins are written together, in one `UpdateAsync`. In the test, the first write commits and then reports an error (`failAfterWrite`), as a timed-out real write can. The caller retries; the callback sees `receipt-42` already in `grants` and adds nothing. The player ends with 150 coins, not 200. Developer product receipts (the first book's Chapter 17) work exactly this way, with the receipt's purchase id as the grant id. Prune old grant ids after a few weeks so the table does not grow forever.

**Exercise 9.2: A migration with a test.** `makeStep4` takes the item catalogue as an argument and returns the step, so the step stays a pure function of its inputs and is easy to test. Items whose definition no longer exists get rarity `"common"` rather than an error: a migration must never fail on unexpected data, because a failed migration means a player who cannot load. The test runs a version-1 profile through all three steps to version 4, and a version-3 profile with a known and an unknown item.

**Exercise 9.3: Lock refresh.** The lock's `at` time changes only when the profile is saved. With autosave off, a player who stays 45 minutes has a lock 45 minutes old, which another server considers stale (the timeout is 30 minutes) and may take. The first server's next save is then refused and the player loses everything since they joined. This is why the autosave loop also serves as the lock's heartbeat, and why its interval must be much shorter than the stale timeout.

**Exercise 9.4: Two trades at once.** In Rift Raiders, trade requests for one player run under that player's mutex (Chapter 7), so they are processed one after the other. The first, to Bob, locks the rifle in its prepare step; the second, to Carol, finds the rifle locked and is refused with "items not available". Even without the mutex, the lock check happens before any yield in `execute`, so the second trade cannot pass it while the first is pending.

**Exercise 9.5: Duplicate detector.** One pass over all items builds a map from item id to the keys holding it; a second pass over that map keeps ids with more than one holder. Each item is touched a constant number of times, so the time grows with the total number of items. In production this runs as an offline job over exported profiles, not in a game server.

```luau
local Spec = require("./Spec")
local FakeDataStore = require("./FakeDataStore")
local ProfileStore = require("./ProfileStore")
local Migrations = require("./Migrations")
local TradeLedger = require("./TradeLedger")
local Ch9 = require("./sol/Ch9")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

local function fakeClock(t)
	return { now = function() return t end, advance = function(s) t += s end }
end
local steps = {
	function(d) return { coins = d.coins, items = {} } end,
	function(d) return { coins = d.coins, items = d.items, pending = {}, locked = {}, applied = {} } end,
}
local function options()
	return { template = function() return { coins = 0, items = {}, pending = {}, locked = {}, applied = {} } end,
		migrations = steps, staleAfter = 1800, retries = 3, sleep = function() end }
end

describe("Exercise 9.1 idempotent grants", function()
	it("adds coins once even when a committed write reports failure", function()
		local store = FakeDataStore.new()
		store.values.k = { coins = 100 }
		store.failAfterWrite = true
		local ok = pcall(function()
			store:updateAsync("k", function(d) Ch9.grantOnce(d, "receipt-42", 50) return d end)
		end)
		expect(ok).toBe(false) -- the caller sees an error...
		store:updateAsync("k", function(d) Ch9.grantOnce(d, "receipt-42", 50) return d end) -- ...and retries
		expect(store:peek("k").coins).toBe(150)
	end)
end)

describe("Exercise 9.2 migration to version 4", function()
	it("runs a version-1 profile through every step", function()
		local catalogue = { pulse_rifle = { rarity = "rare" } }
		local all = { steps[1], steps[2], Ch9.makeStep4(catalogue) }
		local v1 = { coins = 30 }
		local data, version = Migrations.run(v1, 1, all)
		expect(version).toBe(4)
		expect(data).toEqual({ credits = 30, items = {}, pending = {}, locked = {}, applied = {} })
		local v3 = { coins = 1, items = { ["i1"] = "pulse_rifle", ["i2"] = "mystery" }, pending = {}, locked = {}, applied = {} }
		local upgraded = Migrations.run(v3, 3, all)
		expect(upgraded.items).toEqual({ i1 = { def = "pulse_rifle", rarity = "rare" }, i2 = { def = "mystery", rarity = "common" } })
	end)
end)

describe("Exercise 9.3 lock refresh", function()
	it("loses a profile whose lock was never refreshed for 45 minutes", function()
		local store, clock = FakeDataStore.new(), fakeClock(0)
		local a = ProfileStore.new(store, clock, "server-a", options())
		local b = ProfileStore.new(store, clock, "server-b", options())
		local pa = a:load("u").profile
		clock.advance(45 * 60) -- no autosave: lock last written at time 0
		expect(b:load("u").ok).toBe(true) -- another server may take it
		expect(a:save(pa)).toBe(false)
		expect(pa.lostLock).toBe(true)
	end)
end)

describe("Exercise 9.4 two trades for one item", function()
	it("the first locks the rifle; the second is refused", function()
		local store, clock = FakeDataStore.new(), fakeClock(0)
		local ps = ProfileStore.new(store, clock, "s", options())
		local ctx = { profiles = ps, trades = FakeDataStore.new(), now = clock.now }
		local alice, bob, carol = ps:load("alice").profile, ps:load("bob").profile, ps:load("carol").profile
		alice.data.items = { rifle = "pulse_rifle" }
		local ok1 = TradeLedger.execute(ctx, { id = "t-bob", a = alice, b = bob, giveA = { "rifle" }, giveB = {} })
		local ok2, why = TradeLedger.execute(ctx, { id = "t-carol", a = alice, b = carol, giveA = { "rifle" }, giveB = {} })
		expect(ok1).toBe(true)
		expect(ok2).toBe(false)
		expect(why).toBe("items not available")
		expect(bob.data.items.rifle).toBe("pulse_rifle")
	end)
end)

describe("Exercise 9.5 duplicate detector", function()
	it("finds items held by more than one profile", function()
		local dupes = Ch9.findDuplicates({
			{ key = "alice", items = { a = 1, x = 1 } },
			{ key = "bob", items = { b = 1, x = 1 } },
			{ key = "carol", items = { x = 1, c = 1 } },
		})
		expect(dupes).toEqual({ x = { "alice", "bob", "carol" } })
	end)
end)
Spec.run()
```

### Chapter 10

Exercises 10.1, 10.2 and 10.4 were run as tests and pass. The functions:

```luau
--!strict
-- Solutions to Exercises 10.1, 10.2 and 10.4. Runs in any Luau.
local Matchmaker = require("./Matchmaker")
local Rng = require("./Rng")

local Ch10 = {}

-- 10.1: five bands of 400 rating points from 1000; the ends are open.
function Ch10.bandFor(skill: number): number
	return math.clamp(math.floor((skill - 1000) / 400) + 2, 1, 5)
end

-- 10.2: simulates arrivals and matching; returns the longest wait seen.
function Ch10.longestWait(spreadPerSecond: number, seed: number): number
	local rng = Rng.new(seed)
	local rules = { maxPlayers = 16, minPlayers = 8, baseSpread = 100, spreadPerSecond = spreadPerSecond, startPartialAfter = 60 }
	local waiting = {}
	local longest = 0
	local nextId = 0
	for second = 0, 600, 2 do
		-- About one squad every 3 seconds.
		for _ = 1, (if rng:next() < 2 / 3 then 1 else 0) do
			nextId += 1
			table.insert(waiting, { id = "s" .. nextId, size = rng:int(1, 4), skill = rng:int(800, 2600), queuedAt = second, region = "eu" })
		end
		local matches, left = Matchmaker.form(waiting, second, rules)
		for _, m in matches do
			for _, t in m.tickets do
				longest = math.max(longest, second - t.queuedAt)
			end
		end
		waiting = left
	end
	for _, t in waiting do
		longest = math.max(longest, 600 - t.queuedAt)
	end
	return longest
end

-- 10.4: a counter sharded over keys of a (fake) memory store hash map.
function Ch10.newShardedCounter(shards: number)
	local localTotal = 0
	local c = {}
	function c.add(n: number)
		localTotal += n
	end
	function c.flush(map, rng: Rng.Rng)
		if localTotal == 0 then
			return
		end
		local amount = localTotal
		local key = "kills:" .. rng:int(0, shards - 1)
		map:UpdateAsync(key, function(v)
			return (v or 0) + amount
		end, 3600)
		localTotal = 0 -- only after the write succeeded
	end
	function c.read(map): number
		local total = 0
		for i = 0, shards - 1 do
			total += map:GetAsync("kills:" .. i) or 0
		end
		return total
	end
	return c
end

return Ch10
```

**Exercise 10.1: Skill bands.** Bands are 400 rating points wide starting at 1,000, with the lowest and highest bands open-ended: under 1,000 is band 1, 1,000 to 1,399 band 2, up to 2,200 and above in band 5. The matchmaker for a region reads the anchor's own band first, and once the spread has widened past the anchor's distance to a band boundary, it also reads the neighbouring band. A squad at 1,390 can therefore be matched with squads at 1,410 after a short wait, even though they are in different shards. Bands spread the request load across five sorted maps; the widening spread still guarantees that nobody waits forever.

**Exercise 10.2: Fairness test.** The simulation adds a squad with probability two thirds every 2 seconds (about one every 3 seconds), runs the matchmaker every 2 seconds for 10 minutes, and records the longest wait, over five random seeds:

| Spread growth (rating per second) | Longest wait |
| --- | --- |
| 2 | 148 s |
| 5 | 100 s |
| 10 | 78 s |
| 20 | 64 s |
| 40 | 66 s |

The smallest growth that kept every wait under 90 seconds was 10 points per second, the value Rift Raiders uses. Beyond about 20, faster widening stops helping: waits are then limited by how quickly enough squads arrive to reach 8 players, not by skill. At this arrival rate the queue is thin; with more players, every setting gives shorter waits and the trade-off shifts towards keeping the spread tight for better matches.

**Exercise 10.3: Queue reader safety.** If the matchmaker crashes after reserving a server but before removing the tickets, the tickets are still in the queue (or, with a `MemoryStoreQueue`, become visible again after the invisibility timeout), and the next matchmaker will match those squads again and reserve another server. The first reserved server stays empty and shuts itself down after two minutes: wasted, but harmless. What stops a squad being sent to two rifts is the assignment write: `UpdateAsync` on `assign:<squadId>` writes only if no assignment exists. If the crashed matchmaker had already written some assignments, the new one cannot overwrite them, and those squads go to the first server; the rest go to the second. A partly filled rift then starts as a partial rift.

**Exercise 10.4: Sharded counter.** Each server keeps a local total and, on flush, adds it to one random shard with `UpdateAsync`, resetting its local total only after the write succeeds, so a failed write is retried on the next flush rather than lost. Reading sums all shards. In the test, 50 simulated servers each add random amounts for 20 rounds and flush; the sum of the shards equals the exact total.

**Exercise 10.5: Invite expiry.** Store each invite in the hash map as `invite:<inviteId>` holding the squad id, the inviter and the invitee, with a 60-second expiration; the message to Bob's server carries only the invite id. When Bob clicks Accept, his server:

1. Reads `invite:<inviteId>`. If it is gone, the invite expired: show "This invite has expired".
2. Checks the invite's invitee is Bob, so a forged id cannot be used.
3. Calls `UpdateAsync` on `squad:<squadId>`, adding Bob only if the squad still exists and has room, which answers "the squad filled up" without any message having arrived.
4. Removes the invite key.

Because the memory store holds the invite with its own expiry, no server needs to remember to cancel it, and a lost message only means Bob never saw an invite that would have expired anyway.

```luau
local Spec = require("./Spec")
local Ch10 = require("./sol/Ch10")
local FakeMemoryStore = require("./FakeMemoryStore")
local Rng = require("./Rng")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

describe("Exercise 10.1 skill bands", function()
	it("maps ratings to five bands", function()
		expect(Ch10.bandFor(500)).toBe(1)
		expect(Ch10.bandFor(1100)).toBe(2)
		expect(Ch10.bandFor(1500)).toBe(3)
		expect(Ch10.bandFor(1900)).toBe(4)
		expect(Ch10.bandFor(2600)).toBe(5)
	end)
end)

describe("Exercise 10.2 fairness", function()
	it("finds the smallest spread growth that keeps waits under 90 s", function()
		local results = {}
		local smallest = nil
		for _, rate in { 2, 5, 10, 20, 40 } do
			local worst = 0
			for seed = 1, 5 do worst = math.max(worst, Ch10.longestWait(rate, seed)) end
			results[rate] = worst
			if smallest == nil and worst < 90 then smallest = rate end
		end
		print(string.format("    longest wait: rate 2 -> %ds, 5 -> %ds, 10 -> %ds, 20 -> %ds, 40 -> %ds; smallest under 90 s: %s",
			results[2], results[5], results[10], results[20], results[40], tostring(smallest)))
		expect(smallest ~= nil).toBe(true)
	end)
end)

describe("Exercise 10.4 sharded counter", function()
	it("50 servers add up exactly after flushing", function()
		local map = FakeMemoryStore.new(function() return 0 end)
		local rng = Rng.new(9)
		local expected = 0
		local servers = {}
		for i = 1, 50 do servers[i] = Ch10.newShardedCounter(32) end
		for _ = 1, 20 do
			for _, s in servers do
				local n = rng:int(0, 30)
				s.add(n)
				expected += n
			end
			for _, s in servers do s.flush(map, rng) end
		end
		expect(servers[1].read(map)).toBe(expected)
	end)
end)
Spec.run()
```

### Chapter 11

Exercises 11.1, 11.2, 11.4 and 11.5 were run as tests and pass; Exercise 11.3 was run as a benchmark. The functions:

```luau
--!strict
-- Solutions to Exercises 11.1, 11.2, 11.4 and 11.5. Runs in any Luau.
local Ch11 = {}

-- 11.1: two runner functions chosen once, so the per-system cost of an
-- unused flag is zero. begin/finish default to debug.profilebegin/end.
function Ch11.makeRunner(profile: boolean, begin: ((string) -> ())?, finish: (() -> ())?)
	if not profile then
		return function(systems, world, c, dt)
			for _, s in systems do
				s.fn(world, c, dt)
			end
		end
	end
	local b = begin or (debug :: any).profilebegin
	local f = finish or (debug :: any).profileend
	return function(systems, world, c, dt)
		for _, s in systems do
			b(s.name)
			s.fn(world, c, dt)
			f()
		end
	end
end

-- 11.2: LRU cache. A doubly linked list (most recent at the head) plus a
-- map from key to node gives constant-time get, set and eviction.
function Ch11.newLru(capacity: number)
	local map = {}
	local head = { key = nil, value = nil, prev = nil, next = nil } :: any -- sentinel
	local tail = { key = nil, value = nil, prev = head, next = nil } :: any -- sentinel
	head.next = tail
	local size = 0
	local function unlink(n)
		n.prev.next = n.next
		n.next.prev = n.prev
	end
	local function pushFront(n)
		n.next = head.next
		n.prev = head
		head.next.prev = n
		head.next = n
	end
	local cache = {}
	function cache.get(key)
		local n = map[key]
		if not n then
			return nil
		end
		unlink(n)
		pushFront(n)
		return n.value
	end
	function cache.set(key, value)
		local n = map[key]
		if n then
			n.value = value
			unlink(n)
			pushFront(n)
			return
		end
		if size == capacity then
			local oldest = tail.prev
			unlink(oldest)
			map[oldest.key] = nil
			size -= 1
		end
		n = { key = key, value = value }
		pushFront(n)
		map[key] = n
		size += 1
	end
	function cache.size(): number
		return size
	end
	return cache
end

-- 11.4: a slicer with two priorities and a starvation guard.
function Ch11.newPrioritySlicer(budget: number, clock: () -> number, starveFrames: number)
	local high, low = {}, {}
	local framesSinceLow = 0
	local s = {}
	function s.push(work: () -> (), priority: "high" | "low")
		table.insert(if priority == "high" then high else low, work)
	end
	function s.step(): (number, number)
		local start = clock()
		local ranHigh, ranLow = 0, 0
		while #high > 0 and (ranHigh == 0 or clock() - start < budget) do
			table.remove(high, 1)()
			ranHigh += 1
		end
		framesSinceLow += 1
		local mustRunLow = framesSinceLow >= starveFrames
		while #low > 0 and (clock() - start < budget or (mustRunLow and ranLow == 0)) do
			table.remove(low, 1)()
			ranLow += 1
		end
		if ranLow > 0 then
			framesSinceLow = 0
		end
		return ranHigh, ranLow
	end
	return s
end

-- 11.5: least-squares slope of the samples, in units per loop.
function Ch11.slope(samples: { number }): number
	local n = #samples
	local meanX, meanY = (n + 1) / 2, 0
	for _, y in samples do
		meanY += y / n
	end
	local num, den = 0, 0
	for i, y in samples do
		num += (i - meanX) * (y - meanY)
		den += (i - meanX) ^ 2
	end
	return if den > 0 then num / den else 0
end

function Ch11.isLeaking(samples: { number }, threshold: number): boolean
	return #samples >= 3 and Ch11.slope(samples) > threshold
end

return Ch11
```

**Exercise 11.1: Label the systems.** `makeRunner` returns one of two functions, chosen once when the game starts. With profiling off, the loop contains no flag check and no label calls at all; with it on, every system is wrapped. Checking the flag inside the loop would cost a branch per system per frame forever, for a feature used only while investigating. Choosing the function once moves the decision out of the hot path entirely. The profiler functions are passed in so the test can record the labels; in Roblox they default to `debug.profilebegin` and `debug.profileend`.

**Exercise 11.2: A bounded cache.** The cache keeps entries in a doubly linked list ordered by use, most recent at the front, with sentinel nodes at both ends so there are no special cases for empty lists. A map from key to node finds any entry at once. `get` moves the entry to the front; `set` on a full cache removes the node before the back sentinel, which is the least recently used. Every operation touches a fixed number of nodes, so all are constant time.

**Exercise 11.3: Measure a myth yourself.**

```luau
-- Exercise 11.3: three ways to walk a 10,000-element array.
local Bench = require("./Bench")
local t = table.create(10000)
for i = 1, 10000 do t[i] = i end
local sink = 0
Bench.report({
	Bench.measure("generalised: for i, v in t", 2000, function(n)
		for _ = 1, n do for _, v in t do sink += v end end
	end),
	Bench.measure("ipairs(t)", 2000, function(n)
		for _ = 1, n do for _, v in ipairs(t) do sink += v end end
	end),
	Bench.measure("numeric: for i = 1, #t do t[i]", 2000, function(n)
		for _ = 1, n do for i = 1, #t do sink += t[i] end end
	end),
})
```

On the open-source Luau VM with the safe environment on, best of five rounds over a 10,000-element array: generalised iteration 100.4 us, `ipairs` 100.0 us, the numeric loop 95.9 us. All three are within 5 percent. Luau optimises all of them, so choose by clarity: generalised iteration (`for i, v in t`) for most code, a numeric loop when you need the index arithmetic. One more finding from writing this book: with the safe environment turned off (for example after a script replaces a built-in global), `ipairs` measured more than twice as slow, because Luau can no longer assume `ipairs` is the real built-in. Never assign to built-in globals.

**Exercise 11.4: Slicer with priorities.** High-priority work runs first, always at least one item. Low-priority work runs only if budget remains, except that once 10 frames have passed without any low-priority item running, one runs regardless. In the test, 100 high-priority items each fill the budget for many frames; the single low-priority item runs on frame 10, exactly when the starvation guard allows.

**Exercise 11.5: Heap watcher.** Comparing the first and last samples is fooled by noise: one high sample at the end looks like a leak. The least-squares slope uses every sample, so random noise largely cancels. In the test, a flat series with noise of plus or minus 300 KB has a slope near zero, while a series growing 120 KB per loop under the same noise is flagged. Choose the threshold from a known-good build's measured slope, with a margin.

```luau
local Spec = require("./Spec")
local Ch11 = require("./sol/Ch11")
local Rng = require("./Rng")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

describe("Exercise 11.1 profiled runner", function()
	it("labels each system only when profiling", function()
		local labels = {}
		local systems = { { name = "move", fn = function() end }, { name = "expire", fn = function() end } }
		Ch11.makeRunner(true, function(n) table.insert(labels, n) end, function() table.insert(labels, "end") end)(systems, nil, nil, 0)
		expect(labels).toEqual({ "move", "end", "expire", "end" })
		Ch11.makeRunner(false)(systems, nil, nil, 0) -- no profiler functions needed at all
	end)
end)

describe("Exercise 11.2 LRU cache", function()
	it("evicts the least recently used entry", function()
		local c = Ch11.newLru(2)
		c.set("a", 1) c.set("b", 2)
		expect(c.get("a")).toBe(1) -- a is now most recent
		c.set("c", 3) -- evicts b
		expect(c.get("b")).toBeNil()
		expect(c.get("a")).toBe(1)
		expect(c.get("c")).toBe(3)
		expect(c.size()).toBe(2)
	end)
end)

describe("Exercise 11.4 priority slicer", function()
	it("runs high first and never starves low", function()
		local t = 0
		local s = Ch11.newPrioritySlicer(0.002, function() return t end, 10)
		for _ = 1, 100 do s.push(function() t += 0.001 end, "high") end
		s.push(function() t += 0.001 end, "low")
		local lowRanAt = nil
		for frame = 1, 12 do
			local _, low = s.step()
			if low > 0 and not lowRanAt then lowRanAt = frame end
		end
		expect(lowRanAt).toBe(10)
	end)
end)

describe("Exercise 11.5 heap watcher", function()
	it("ignores noise and catches slow growth", function()
		local rng = Rng.new(4)
		local flat, growing = {}, {}
		for i = 1, 30 do
			flat[i] = 50000 + rng:int(-300, 300)
			growing[i] = 50000 + i * 120 + rng:int(-300, 300)
		end
		expect(Ch11.isLeaking(flat, 50)).toBe(false)
		expect(Ch11.isLeaking(growing, 50)).toBe(true)
	end)
end)
Spec.run()
```

### Chapter 12

Exercises 12.1 to 12.4 were run as tests and pass; they are listed after the answers.

**Exercise 12.1: Serial fallback.** The serial version loops over the chunks and calls the same `ChunkGen.generate` (here `ChunkSeed.generate`) directly, storing results under the same `"cx,cz"` keys in a plain table. Because each chunk's result depends only on the world seed and its coordinates, the serial version, the parallel version and any shuffled order produce identical tables; the test generates 36 chunks in map order and in a shuffled order and compares them. Having both versions makes the parallel one testable: the serial version runs anywhere (CI, Lune, the test runner), and a single comparison test in Studio ("parallel result equals serial result for seed 7") then proves the parallel plumbing without re-testing the generator. It is also the fallback on devices where parallel work is undesirable.

**Exercise 12.2: Balancing with estimates.** With 6 ruins (cost 10), 20 forests (3) and 38 plains (1), the total is 158 units; with 8 workers, no assignment can finish in less than 158 / 8 = 19.75, and in whole units, 20. Round-robin in map order gives worker 1 to 6 a ruin each plus their share of forests and plains, and worker 1 ends with 23 units. `Partition.balance` reaches 20, the best possible. Three units out of twenty is a 15 percent longer generation time for round-robin; with a few more expensive chunks the gap grows, and LPT's guarantee (never worse than 4/3 of the optimum) is what keeps worst cases bounded.

**Exercise 12.3: Seed quality.** The 4,096 first values, one per chunk generator in a 64 by 64 area, fall into 10 equal buckets with every bucket between 300 and 520 (the expected count is about 410). Nearby coordinates would be the most likely to show patterns if the hash were weak; the bit-mixing in `ChunkSeed.mix` spreads them out. A stricter check would use a chi-squared test (Chapter 16 introduces the statistics), but bucket counts catch the common failure, which is seeds so similar that neighbouring chunks look alike.

**Exercise 12.4: Synchronise less.** Over 600 frames with 5 target changes, writing the attribute every frame means 600 serial switches; writing only when the target changes means 5. Each switch makes the Actor's thread wait for the next serial phase and then rejoin parallel work, so the check removes more than 99 percent of that overhead.

**Exercise 12.5: Race on destruction.** In the serial part, check before acting, and act only if this Actor is first:

```luau
--!strict
-- Serial part of a crate-hit handler, after task.synchronize() (Studio)
local function onCrateHit(crate: Model, player: Player)
	-- Another Actor may already have opened this crate in this serial phase.
	if crate.Parent == nil or crate:GetAttribute("Opened") then
		return
	end
	crate:SetAttribute("Opened", true)
	crate:Destroy()
	-- Grant loot to player here, from server-side state.
end
```

The check must run after `task.synchronize()`, because in the parallel phase both Actors could read "not opened" at the same moment and both decide to act. Serial phases run one script at a time, so the first Actor's attribute write and `Destroy` are complete before the second Actor's serial code starts, and the second sees the crate gone. This is the same check-then-act rule as Chapter 7's duplication bugs, with Actors in place of remote calls.

```luau
local Spec = require("./Spec")
local Partition = require("./Partition")
local ChunkSeed = require("./ChunkSeed")
local Rng = require("./Rng")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

-- 12.1: the serial fallback produces the same table the parallel pool would.
local function generateSerial(seed, chunks)
	local results = {}
	for _, c in chunks do results[c[1] .. "," .. c[2]] = ChunkSeed.generate(seed, c[1], c[2]) end
	return results
end

describe("Exercise 12.1 serial fallback", function()
	it("matches results generated in a shuffled order", function()
		local chunks = {}
		for cx = 0, 5 do for cz = 0, 5 do table.insert(chunks, { cx, cz }) end end
		local shuffled = table.clone(chunks)
		Rng.new(3):shuffle(shuffled)
		expect(generateSerial(7, chunks)).toEqual(generateSerial(7, shuffled))
	end)
end)

describe("Exercise 12.2 balancing with estimates", function()
	it("compares round-robin with LPT", function()
		local costs = {}
		for i = 1, 6 do table.insert(costs, 10) end
		for i = 1, 20 do table.insert(costs, 3) end
		for i = 1, 38 do table.insert(costs, 1) end
		local loads = table.create(8, 0)
		for i, c in costs do loads[(i - 1) % 8 + 1] += c end
		local roundRobin = math.max(table.unpack(loads))
		local _, lpt = Partition.balance(costs, 8)
		print(string.format("    round-robin makespan %d, LPT makespan %d, lower bound %.1f", roundRobin, lpt, (60 + 60 + 38) / 8))
		expect(roundRobin).toBe(23)
		expect(lpt).toBe(20)
	end)
end)

describe("Exercise 12.3 seed quality", function()
	it("first values of 4,096 chunk generators fill 10 buckets evenly", function()
		local buckets = table.create(10, 0)
		for cx = 0, 63 do
			for cz = 0, 63 do
				local v = Rng.new(ChunkSeed.of(42, cx, cz)):next()
				local b = math.floor(v * 10) + 1
				buckets[b] += 1
			end
		end
		for _, n in buckets do expect(n >= 300 and n <= 520).toBe(true) end
	end)
end)

describe("Exercise 12.4 synchronise less", function()
	it("counts serial switches with and without the change check", function()
		local function shouldWrite(prev, cur) return prev ~= cur end
		local target, prev = 0, 0
		local withCheck, without = 0, 0
		for frame = 1, 600 do
			if frame % 120 == 0 then target += 1 end -- 5 changes
			without += 1
			if shouldWrite(prev, target) then withCheck += 1 prev = target end
		end
		expect(withCheck).toBe(5)
		expect(without).toBe(600)
	end)
end)
Spec.run()
```

### Chapter 13

All five exercises were run as tests and pass. The solution functions:

```luau
--!strict
-- Solutions to Exercises 13.1, 13.2, 13.4 and 13.5. Runs in any Luau.
local Store = require("./Store")

local Ch13 = {}

local RARITY = { common = 1, rare = 2, epic = 3, legendary = 4 }

-- 13.1: inventory reducer with filter and sort, and a memoised selector.
function Ch13.reducer(state: any, action: any): any
	if action.type == "setSort" then
		if state.sort == action.sort then
			return state
		end
		local new = table.clone(state)
		new.sort = action.sort
		return new
	elseif action.type == "setFilter" then
		if state.filter == action.filter then
			return state
		end
		local new = table.clone(state)
		new.filter = action.filter
		return new
	end
	return state
end

Ch13.visibleItems = Store.memo(function(state: any)
	local out = {}
	for _, item in state.items do
		if state.filter == "all" or item.kind == state.filter then
			table.insert(out, item)
		end
	end
	table.sort(out, function(a, b)
		if state.sort == "rarity" and a.rarity ~= b.rarity then
			return RARITY[a.rarity] > RARITY[b.rarity]
		elseif state.sort == "newest" and a.acquiredAt ~= b.acquiredAt then
			return a.acquiredAt > b.acquiredAt
		end
		return a.name < b.name
	end)
	return out
end)

-- 13.2: undo for any reducer.
function Ch13.withUndo(reducer: (any, any) -> any, limit: number)
	return function(wrapped: any, action: any): any
		if action.type == "undo" then
			local past = wrapped.past
			if #past == 0 then
				return wrapped
			end
			local newPast = table.clone(past)
			local previous = table.remove(newPast)
			return { present = previous, past = newPast }
		end
		local next = reducer(wrapped.present, action)
		if next == wrapped.present then
			return wrapped
		end
		local newPast = table.clone(wrapped.past)
		table.insert(newPast, wrapped.present)
		if #newPast > limit then
			table.remove(newPast, 1)
		end
		return { present = next, past = newPast }
	end
end

-- 13.4: window over rows of different heights. prefix[i] is the top of row i.
function Ch13.prefix(heights: { number }): { number }
	local p = table.create(#heights + 1)
	p[1] = 0
	for i, h in heights do
		p[i + 1] = p[i] + h
	end
	return p
end

-- The row containing pixel y: the largest i with prefix[i] <= y.
local function rowAt(prefix: { number }, rows: number, y: number): number
	local lo, hi = 1, rows
	while lo < hi do
		local mid = (lo + hi + 1) // 2
		if prefix[mid] <= y then
			lo = mid
		else
			hi = mid - 1
		end
	end
	return lo
end

function Ch13.windowVariable(prefix: { number }, scrollY: number, viewHeight: number, buffer: number)
	local rows = #prefix - 1
	if rows == 0 then
		return { first = 1, last = 0, offset = 0 }
	end
	local total = prefix[rows + 1]
	local y = math.clamp(scrollY, 0, math.max(0, total - viewHeight))
	local first = math.max(1, rowAt(prefix, rows, y) - buffer)
	local last = math.min(rows, rowAt(prefix, rows, math.max(y, y + viewHeight - 1e-9)) + buffer)
	return { first = first, last = last, offset = prefix[first] }
end

-- 13.5: remembers the selection in each open menu.
function Ch13.newSelectionStack()
	local stack: { { menu: string, selected: string? } } = {}
	local s = {}
	function s.push(menu: string, selectedBefore: string?)
		table.insert(stack, { menu = menu, selected = selectedBefore })
	end
	-- Closes the top menu; returns the element to select in the menu below.
	function s.pop(): string?
		local top = table.remove(stack)
		return if top then top.selected else nil
	end
	function s.depth(): number
		return #stack
	end
	return s
end

return Ch13
```

**Exercise 13.1: Sorting reducer.** `setSort` returns the same state table when the mode is already set, so the store sees no change and tells nobody; the test's listener count proves it (three real changes, one repeated sort ignored). The selector filters, then sorts with a tie-breaker on name, so equal-rarity items always appear in the same order. A sort without a tie-breaker can shuffle equal items between renders, which looks like a bug to players.

**Exercise 13.2: Undo.** `withUndo` wraps the state as `{ present, past }`. Any action that changes `present` pushes the old present onto `past`, dropping the oldest beyond the limit; `undo` pops it back. Because the inner reducer returns the same table for no-ops, no-ops never fill the history with duplicates. Undoing with an empty history returns the same state, so it is itself a no-op.

**Exercise 13.3: Diamond dependencies.** Setting `a` marks `b`, `c` and `d` stale. Sorting by depth recomputes `b` and `c` (depth 1) before `d` (depth 2), so `d` runs once and sees both new inputs: it recomputes exactly once and equals 10 + 6 = 16. Without the ordering, a naive implementation might recompute `d` as soon as `b` changed, with `c` still old (a **glitch**: a momentarily wrong value, 10 + 2 = 12, that observers could see), and then again after `c` changed.

**Exercise 13.4: Variable row heights.** The prefix sum stores the top pixel of each row, so the row containing pixel `y` is the last row whose top is at or above `y`, found by binary search in logarithmic time. The window runs from the row at the top of the view to the row at its bottom edge, plus the buffer. The test compares against a brute-force scan of all 300 rows at seven scroll positions, including the ends and beyond. When a row expands, rebuild the prefix sums from that row onward (linear in the worst case, and only on expand, not on scroll).

**Exercise 13.5: Selection memory.** Opening a menu pushes the menu id and the element that was selected before it opened; closing pops and returns that element for `GuiService.SelectedObject`. The test opens three nested menus and closes them, restoring the selection at each level.

```luau
local Spec = require("./Spec")
local Store = require("./Store")
local Reactive = require("./Reactive")
local Ch13 = require("./sol/Ch13")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

local items = {
	{ name = "Cape", kind = "cosmetic", rarity = "epic", acquiredAt = 3 },
	{ name = "Rifle", kind = "weapon", rarity = "rare", acquiredAt = 1 },
	{ name = "Blade", kind = "weapon", rarity = "legendary", acquiredAt = 2 },
}

describe("Exercise 13.1 sorting", function()
	it("sorts and filters, and ignores a repeated sort", function()
		local store = Store.new(Ch13.reducer, { items = items, filter = "all", sort = "name" })
		local calls = 0
		store:subscribe(function() calls += 1 end)
		local names = function() local o = {} for _, i in Ch13.visibleItems(store:getState()) do table.insert(o, i.name) end return o end
		expect(names()).toEqual({ "Blade", "Cape", "Rifle" })
		store:dispatch({ type = "setSort", sort = "rarity" })
		expect(names()).toEqual({ "Blade", "Cape", "Rifle" })
		store:dispatch({ type = "setSort", sort = "newest" })
		expect(names()).toEqual({ "Cape", "Blade", "Rifle" })
		store:dispatch({ type = "setSort", sort = "newest" })
		store:dispatch({ type = "setFilter", filter = "weapon" })
		expect(names()).toEqual({ "Blade", "Rifle" })
		expect(calls).toBe(3)
	end)
end)

describe("Exercise 13.2 undo", function()
	it("undoes two filter changes", function()
		local r = Ch13.withUndo(Ch13.reducer, 20)
		local store = Store.new(r, { present = { items = items, filter = "all", sort = "name" }, past = {} })
		store:dispatch({ type = "setFilter", filter = "weapon" })
		store:dispatch({ type = "setFilter", filter = "cosmetic" })
		store:dispatch({ type = "undo" })
		expect(store:getState().present.filter).toBe("weapon")
		store:dispatch({ type = "undo" })
		expect(store:getState().present.filter).toBe("all")
		store:dispatch({ type = "undo" }) -- nothing left: unchanged
		expect(store:getState().present.filter).toBe("all")
	end)
end)

describe("Exercise 13.3 diamond", function()
	it("recomputes d once per change of a", function()
		local a = Reactive.Value(1)
		local b = Reactive.Computed(function(use) return use(a) * 2 end)
		local c = Reactive.Computed(function(use) return use(a) + 1 end)
		local runs = 0
		local d = Reactive.Computed(function(use) runs += 1 return use(b) + use(c) end)
		runs = 0
		Reactive.set(a, 5)
		expect(runs).toBe(1)
		expect(Reactive.peek(d)).toBe(16)
	end)
end)

describe("Exercise 13.4 variable heights", function()
	it("matches a brute-force scan", function()
		local heights = {}
		for i = 1, 300 do heights[i] = if i % 7 == 0 then 96 else 48 end
		local prefix = Ch13.prefix(heights)
		for _, scroll in { 0, 10, 480, 4799, 4800, 9000, 1e9 } do
			local w = Ch13.windowVariable(prefix, scroll, 576, 2)
			-- Brute force: rows overlapping [y, y + 576).
			local total = prefix[#prefix]
			local y = math.clamp(scroll, 0, total - 576)
			local first, last = nil, nil
			for i = 1, 300 do
				if prefix[i + 1] > y and prefix[i] < y + 576 then
					first = first or i
					last = i
				end
			end
			expect(w.first).toBe(math.max(1, first - 2))
			expect(w.last).toBe(math.min(300, last + 2))
		end
	end)
end)

describe("Exercise 13.5 selection stack", function()
	it("restores selection through three nested menus", function()
		local s = Ch13.newSelectionStack()
		s.push("inventory", "hudButton")
		s.push("itemDetails", "row17")
		s.push("confirmSell", "sellButton")
		expect(s.pop()).toBe("sellButton")
		expect(s.pop()).toBe("row17")
		expect(s.pop()).toBe("hudButton")
		expect(s.pop()).toBeNil()
	end)
end)
Spec.run()
```

### Chapter 14

All five exercises were run as tests and pass. The solution functions:

```luau
--!strict
-- Solutions to Exercises 14.1 to 14.5. Runs in any Luau.
local Rng = require("./Rng")
local RiftLayout = require("./RiftLayout")
local Loot = require("./Loot")

local Ch14 = {}

-- 14.1: L-shaped corridor between two cells, x-first or z-first.
function Ch14.corridorCells(ax: number, az: number, bx: number, bz: number, rng: Rng.Rng): { { number } }
	local cells = {}
	local xFirst = rng:next() < 0.5
	local x, z = ax, az
	table.insert(cells, { x, z })
	local function stepX()
		while x ~= bx do
			x += if bx > x then 1 else -1
			table.insert(cells, { x, z })
		end
	end
	local function stepZ()
		while z ~= bz do
			z += if bz > z then 1 else -1
			table.insert(cells, { x, z })
		end
	end
	if xFirst then
		stepX()
		stepZ()
	else
		stepZ()
		stepX()
	end
	return cells
end

-- 14.2: generate with validation and deterministic rerolls.
function Ch14.generateValid(seed: number, options: any, minRooms: number): (any, number, number)
	for attempt = 0, 9 do
		local layout = RiftLayout.generate(seed + attempt, options)
		if #layout.rooms >= minRooms then
			return layout, seed + attempt, attempt
		end
	end
	error("no valid layout within 10 seeds of " .. seed)
end

-- 14.3: loot table checker.
function Ch14.checkLoot(tables: Loot.Tables, catalogue: { [string]: any }): { string }
	local problems = {}
	local names = {}
	for name in tables do
		table.insert(names, name)
	end
	table.sort(names)
	for _, name in names do
		for i, e in tables[name] do
			if e.weight <= 0 then
				table.insert(problems, `{name}[{i}]: weight must be positive`)
			end
			if e.table and tables[e.table] == nil then
				table.insert(problems, `{name}[{i}]: unknown table {e.table}`)
			end
			if e.item and catalogue[e.item] == nil then
				table.insert(problems, `{name}[{i}]: unknown item {e.item}`)
			end
		end
	end
	-- Cycles: depth-first search over table references.
	local state = {}
	local function visit(name: string, path: { string })
		if state[name] == "done" then
			return
		end
		if state[name] == "visiting" then
			table.insert(problems, "cycle: " .. table.concat(path, " -> ") .. " -> " .. name)
			return
		end
		state[name] = "visiting"
		table.insert(path, name)
		for _, e in tables[name] do
			if e.table and tables[e.table] then
				visit(e.table, path)
			end
		end
		table.remove(path)
		state[name] = "done"
	end
	for _, name in names do
		visit(name, {})
	end
	return problems
end

-- 14.4: effective jackpot rate under pity.
function Ch14.effectiveRate(base: number, guarantee: number, rolls: number, seed: number): number
	local rng = Rng.new(seed)
	local misses, hits = 0, 0
	for _ = 1, rolls do
		local hit
		hit, misses = Loot.rollWithPity(base, guarantee, misses, rng)
		if hit then
			hits += 1
		end
	end
	return hits / rolls
end

-- 14.5: three biomes from low-frequency noise.
function Ch14.biomeAt(seed: number, x: number, z: number): string
	local n = math.noise((x + seed * 13.7) / 300, (z - seed * 7.3) / 300, 1.5)
	if n < -0.13 then
		return "plains"
	elseif n < 0.13 then
		return "ruins"
	end
	return "crystal"
end

return Ch14
```

**Exercise 14.1: Corridor carving.** The corridor walks one cell at a time along one axis to the target's coordinate, then along the other, with the order chosen by the corridor's own generator. The test checks 100 random corridors: each starts in the first room's cell, ends in the second's, and every step moves exactly one cell along one axis, so the corridor has no gaps.

**Exercise 14.2: Rooms of a minimum count.** `generateValid` tries the seed, then `seed + 1`, up to 10 times, and returns the layout, the seed actually used and the number of rerolls. With the book's options on a 400-stud map, rejection sampling always places all 18 rooms, so no rerolls happen. Shrinking the map to 190 studs while asking for 16 rooms of up to 50 studs makes space tight: 39 of 200 seeds needed at least one reroll to reach 12 rooms. The test also regenerates each seed and checks the result is identical, which is the point of rerolling by `seed + 1` instead of at random. At 170 studs some seeds failed all 10 attempts, which is the signal to change the options rather than raise the reroll limit.

**Exercise 14.3: Loot table checker.** The checker reports per-entry problems first, in table-name order, then cycles found by a depth-first search over table references. The test table has a zero weight, an unknown item, an unknown table and a two-table cycle, and the checker reports exactly those four. Run it in CI next to the data tests from Chapter 2; a cycle would otherwise surface only as the "nested too deeply" error in a live server.

**Exercise 14.4: Pity tuning.** With a 1 percent base chance and a 150-roll guarantee, the effective average jackpot rate over a million rolls is about **3.3 percent**: the rising chance adds far more than the guarantee alone suggests, because the quadratic ramp is already well above 1 percent halfway through the window. A search over guarantees from 100 to 600 found that a guarantee of about **410** rolls gives an effective 2 percent. The lesson is that pity systems change the real odds a lot, so publish and test the effective rate, not the base chance.

**Exercise 14.5: Biome blending.** A second noise field with a long wavelength (300 studs) chooses the biome; thresholds of -0.13 and 0.13 split it into three bands. Measured on a grid covering 4,096 by 4,096 studs: plains 33 percent, ruins 32 percent, crystal 35 percent. Perlin noise values cluster around zero, so equal-width bands do not give equal shares; thresholds must be measured, as here, not assumed. To soften the borders, blend the two nearest biomes' terrain heights by how close the noise value is to the threshold.

```luau
local Spec = require("./Spec")
local Ch14 = require("./sol/Ch14")
local Rng = require("./Rng")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

describe("Exercise 14.1 corridors", function()
	it("are connected and run from start to end", function()
		local rng = Rng.new(1)
		for _ = 1, 100 do
			local ax, az, bx, bz = rng:int(0, 50), rng:int(0, 50), rng:int(0, 50), rng:int(0, 50)
			local cells = Ch14.corridorCells(ax, az, bx, bz, rng)
			expect(cells[1]).toEqual({ ax, az })
			expect(cells[#cells]).toEqual({ bx, bz })
			for i = 2, #cells do
				local dx, dz = math.abs(cells[i][1] - cells[i - 1][1]), math.abs(cells[i][2] - cells[i - 1][2])
				expect(dx + dz).toBe(1)
			end
		end
	end)
end)

describe("Exercise 14.2 rerolls", function()
	it("rerolls crowded maps deterministically", function()
		local crowded = { size = 190, rooms = 16, minRoom = 20, maxRoom = 50, gap = 8, loopChance = 0.25 }
		local rerolled = 0
		for seed = 1, 400, 2 do
			local layout, used, attempts = Ch14.generateValid(seed * 1000, crowded, 12)
			expect(#layout.rooms >= 12).toBe(true)
			if attempts > 0 then rerolled += 1 end
			local again = Ch14.generateValid(seed * 1000, crowded, 12)
			expect(again).toEqual(layout)
		end
		print(string.format("    190-stud map: %d of 200 seeds needed a reroll", rerolled))
		expect(rerolled).toBeGreaterThan(0)
	end)
end)

describe("Exercise 14.3 loot checker", function()
	it("finds each kind of problem", function()
		local problems = Ch14.checkLoot({
			a = { { weight = 0, item = "scrap" }, { weight = 1, table = "b" } },
			b = { { weight = 1, table = "a" }, { weight = 1, item = "ghost" }, { weight = 1, table = "missing" } },
		}, { scrap = true })
		expect(problems).toEqual({
			"a[1]: weight must be positive",
			"b[2]: unknown item ghost",
			"b[3]: unknown table missing",
			"cycle: a -> b -> a",
		})
	end)
end)

describe("Exercise 14.4 pity tuning", function()
	it("reports the effective rate and the guarantee for 2%", function()
		local rate150 = Ch14.effectiveRate(0.01, 150, 1000000, 4)
		local best, bestErr = nil, math.huge
		for guarantee = 100, 600, 10 do
			local r = Ch14.effectiveRate(0.01, guarantee, 300000, 5)
			if math.abs(r - 0.02) < bestErr then best, bestErr = guarantee, math.abs(r - 0.02) end
		end
		print(string.format("    guarantee 150: effective %.3f%%; guarantee for 2%%: %d", rate150 * 100, best))
		expect(rate150 > 0.01 and rate150 < 0.05).toBe(true)
		expect(best ~= nil).toBe(true)
	end)
end)

describe("Exercise 14.5 biomes", function()
	it("covers roughly a third each", function()
		local counts = { plains = 0, ruins = 0, crystal = 0 }
		for x = 0, 511, 2 do for z = 0, 511, 2 do
			local b = Ch14.biomeAt(7, x * 8, z * 8)
			counts[b] += 1
		end end
		local total = counts.plains + counts.ruins + counts.crystal
		print(string.format("    plains %.0f%%, ruins %.0f%%, crystal %.0f%%", counts.plains / total * 100, counts.ruins / total * 100, counts.crystal / total * 100))
		for _, n in counts do expect(n / total > 0.2 and n / total < 0.47).toBe(true) end
	end)
end)
Spec.run()
```

### Chapter 15

All five exercises were run as tests and pass. The solution functions:

```luau
--!strict
-- Solutions to Exercises 15.1 to 15.5. Runs in any Luau.
local Check = require("./Check")
local Flags = require("./Flags")
local EventCalendar = require("./EventCalendar")

local Ch15 = {}

-- 15.1: validate a tuning config value key by key. A bad key falls back
-- to its own default; good keys are kept. Problems are returned so the
-- caller can log them (warn in a server).
export type Tuning = { droneHealth: number, lootMultiplier: number, riftMinutes: number }

local TUNING_DEFAULTS: Tuning = { droneHealth = 400, lootMultiplier = 1, riftMinutes = 15 }
Ch15.TUNING_DEFAULTS = TUNING_DEFAULTS

local tuningShape: { [string]: Check.Checker<any> } = {
	droneHealth = Check.number(50, 5000),
	lootMultiplier = Check.number(0, 5),
	riftMinutes = Check.integer(5, 30),
}

function Ch15.validateTuning(raw: any): (Tuning, { string })
	local out = table.clone(TUNING_DEFAULTS)
	local problems = {}
	if type(raw) ~= "table" then
		table.insert(problems, "tuning: expected table, got " .. typeof(raw))
		return out, problems
	end
	local keys = {}
	for key in tuningShape do
		table.insert(keys, key)
	end
	table.sort(keys)
	for _, key in keys do
		local ok, result = tuningShape[key](raw[key], "tuning." .. key)
		if ok then
			(out :: any)[key] = result
		else
			table.insert(problems, result)
		end
	end
	for key in raw do
		if tuningShape[key] == nil then
			table.insert(problems, "tuning." .. tostring(key) .. ": unknown key ignored")
		end
	end
	return out, problems
end

-- 15.2: staged rollout percentage over time.
local DAY = 86400
local PLAN = {
	{ untilDay = 1, percent = 1 },
	{ untilDay = 3, percent = 10 },
	{ untilDay = 5, percent = 50 },
}

function Ch15.rolloutAt(startTime: number, now: number): number
	if now < startTime then
		return 0
	end
	local days = (now - startTime) / DAY
	for _, stage in PLAN do
		if days < stage.untilDay then
			return stage.percent
		end
	end
	return 100
end

function Ch15.isOnStaged(flag: Flags.Flag, name: string, userId: number, version: number, startTime: number, now: number): boolean
	local staged = table.clone(flag)
	staged.rollout = Ch15.rolloutAt(startTime, now)
	return Flags.isOn(staged, name, userId, version)
end

-- 15.3: countdown text for the soonest change.
local function duration(seconds: number): string
	local minutes = math.ceil(seconds / 60)
	if minutes >= 24 * 60 then
		local d = minutes // (24 * 60)
		local h = (minutes % (24 * 60)) // 60
		return string.format("%dd %dh", d, h)
	elseif minutes >= 60 then
		return string.format("%dh %02dm", minutes // 60, minutes % 60)
	end
	return string.format("%dm", minutes)
end

function Ch15.describeNextChange(events: { EventCalendar.Event }, names: { [string]: string }, now: number): string?
	local bestTime: number? = nil
	local bestText = ""
	-- Sort ids so ties break the same way every time.
	local sorted = table.clone(events)
	table.sort(sorted, function(a, b)
		return a.id < b.id
	end)
	for _, e in sorted do
		local name = names[e.id] or e.id
		if e.startsAt > now and (bestTime == nil or e.startsAt < bestTime) then
			bestTime = e.startsAt
			bestText = name .. " starts in " .. duration(e.startsAt - now)
		end
		if e.startsAt <= now and e.endsAt > now and (bestTime == nil or e.endsAt < bestTime) then
			bestTime = e.endsAt
			bestText = name .. " ends in " .. duration(e.endsAt - now)
		end
	end
	return if bestTime then bestText else nil
end

-- 15.4: trade gate. The kill switch wins over everything, testers included.
function Ch15.canStartTrade(
	killSwitches: { [string]: boolean }?,
	flags: { [string]: Flags.Flag }?,
	userIds: { number },
	version: number
): (boolean, string?)
	if killSwitches and killSwitches.trading then
		return false, "Trading is paused for maintenance. Your items are safe."
	end
	local flag = flags and flags.trading
	for _, userId in userIds do
		if not Flags.isOn(flag, "trading", userId, version) then
			return false, "Trading is not available for one of these players yet."
		end
	end
	return true, nil
end

-- 15.5: decode both invite formats; reject anything else.
export type Invite = { squadId: string, fromUserId: number, expiresAt: number? }

local v2 = Check.compile(Check.struct({
	v = Check.integer(2, 2),
	squadId = Check.string(64),
	fromUserId = Check.integer(1),
	expiresAt = Check.number(0),
}), "invite")

local v1 = Check.compile(Check.struct({
	squad = Check.string(64),
	from = Check.integer(1),
}), "invite")

function Ch15.decodeInvite(message: any): (Invite?, string?)
	if type(message) ~= "table" then
		return nil, "invite: expected table"
	end
	if message.v == nil then
		local value, err = v1(message)
		if value == nil then
			return nil, err
		end
		return { squadId = value.squad, fromUserId = value.from, expiresAt = nil }, nil
	end
	local value, err = v2(message)
	if value == nil then
		return nil, err
	end
	return { squadId = value.squadId, fromUserId = value.fromUserId, expiresAt = value.expiresAt }, nil
end

return Ch15
```

**Exercise 15.1: Validate config values.** The validator checks each key on its own, so one bad value falls back to its own default while the good ones are kept. That is kinder than throwing the whole table away: a typo in `lootMultiplier` should not also reset the drone health a designer tuned yesterday. Unknown keys are reported but ignored, which catches a misspelled key name on the dashboard. The test feeds in `lootMultiplier = "2O"` and `riftMinutes = 12.5` and gets exactly three problem lines back. In the server, `warn` each line and also report the count to your monitoring, so a bad publish is noticed in minutes.

**Exercise 15.2: Staged rollout plan.** `rolloutAt` maps elapsed days to 1, 10, 50 and then 100 percent. Because a player's bucket never changes and a larger rollout includes every smaller one, a player in bucket 7 stays off for the first day, comes on at the 10 percent stage, and stays on from then on; the test checks exactly that sequence. Plan the stages so each one runs long enough to see problems in analytics (Chapter 16) before the next.

**Exercise 15.3: Countdown text.** The function looks at every event's start (if it is still ahead) and end (if the event is running) and picks the soonest. Minutes are rounded up, so "starts in 10m" never shows when 9 minutes 20 seconds remain and then jumps to the event already running. The test checks five times, including the moment a higher-priority storm starts in the middle of a double-loot weekend and the moment nothing is left (`nil`, which the UI shows as no banner).

**Exercise 15.4: Kill switch test.** The kill switch is checked first and wins over everything, including testers on the allow list: when trading is paused because of a duplication bug, testers must not keep trading either. A missing flag means off, so a new feature never switches on by accident because its config was not published. Every player in the trade must pass the flag, not only the one who started it.

**Exercise 15.5: Message versioning.** A message with no `v` field is version 1 and is converted into the new shape; a message with `v = 2` must match the new shape exactly; anything else, including `v = 3`, is rejected with a reason. The version 1 branch can be deleted once no server still sends it: after the release that switched to version 2 has fully replaced the old servers (all old servers have closed or been soft-shut-down), plus a margin for messages still in flight, such as invites stored in a memory store with an expiry. A good rule is one full release after the switch.

```luau
local Spec = require("./Spec")
local Ch15 = require("./sol/Ch15")
local Flags = require("./Flags")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

describe("Exercise 15.1 tuning validation", function()
	it("keeps good keys and replaces bad ones with defaults", function()
		local tuning, problems = Ch15.validateTuning({ droneHealth = 800, lootMultiplier = "2O", riftMinutes = 12.5, extra = 1 })
		expect(tuning.droneHealth).toBe(800)
		expect(tuning.lootMultiplier).toBe(1)
		expect(tuning.riftMinutes).toBe(15)
		expect(#problems).toBe(3)
		for _, p in problems do
			print("    " .. p)
		end
	end)
	it("falls back entirely for a non-table", function()
		local tuning, problems = Ch15.validateTuning("oops")
		expect(tuning).toEqual(Ch15.TUNING_DEFAULTS)
		expect(#problems).toBe(1)
	end)
	it("accepts a valid table unchanged", function()
		local tuning, problems = Ch15.validateTuning({ droneHealth = 50, lootMultiplier = 0, riftMinutes = 30 })
		expect(tuning).toEqual({ droneHealth = 50, lootMultiplier = 0, riftMinutes = 30 })
		expect(#problems).toBe(0)
	end)
end)

describe("Exercise 15.2 staged rollout", function()
	local DAY = 86400
	it("follows the plan", function()
		expect(Ch15.rolloutAt(1000, 999)).toBe(0)
		expect(Ch15.rolloutAt(1000, 1000)).toBe(1)
		expect(Ch15.rolloutAt(1000, 1000 + DAY)).toBe(10)
		expect(Ch15.rolloutAt(1000, 1000 + 3 * DAY - 1)).toBe(10)
		expect(Ch15.rolloutAt(1000, 1000 + 3 * DAY)).toBe(50)
		expect(Ch15.rolloutAt(1000, 1000 + 5 * DAY)).toBe(100)
	end)
	it("turns a bucket-7 player on at the 10 percent stage and keeps them on", function()
		local flag = { enabled = true, salt = "newHud" }
		local userId
		for id = 1, 100000 do
			if Flags.bucket(id, "newHud") == 7 then
				userId = id
				break
			end
		end
		expect(userId ~= nil).toBe(true)
		local start = 0
		local seen = {}
		for _, t in { 0, 0.5 * DAY, 1 * DAY, 2 * DAY, 4 * DAY, 6 * DAY } do
			table.insert(seen, Ch15.isOnStaged(flag, "newHud", userId, 120, start, t))
		end
		expect(seen).toEqual({ false, false, true, true, true, true })
	end)
end)

describe("Exercise 15.3 countdown text", function()
	local events = {
		{ id = "dbl", startsAt = 10000, endsAt = 20000, priority = 1, modifiers = { lootMultiplier = 2 } },
		{ id = "storm", startsAt = 15000, endsAt = 18600, priority = 5, modifiers = { lootMultiplier = 3 } },
	}
	local names = { dbl = "Double Loot", storm = "Crystal Storm" }
	it("describes the soonest change", function()
		expect(Ch15.describeNextChange(events, names, 10000 - 3 * 3600)).toBe("Double Loot starts in 3h 00m")
		expect(Ch15.describeNextChange(events, names, 10000 - 7500)).toBe("Double Loot starts in 2h 05m")
		expect(Ch15.describeNextChange(events, names, 15000 - 600)).toBe("Crystal Storm starts in 10m")
		expect(Ch15.describeNextChange(events, names, 18600 - 840)).toBe("Crystal Storm ends in 14m")
		expect(Ch15.describeNextChange(events, names, 19000)).toBe("Double Loot ends in 17m")
		expect(Ch15.describeNextChange(events, names, 20000)).toBe(nil)
	end)
end)

describe("Exercise 15.4 trade gate", function()
	local flags = { trading = { enabled = true, rollout = 0, allow = { 42 } } }
	it("lets testers trade when the flag allows them", function()
		expect((Ch15.canStartTrade({}, flags, { 42 }, 1))).toBe(true)
		expect((Ch15.canStartTrade({}, flags, { 42, 7 }, 1))).toBe(false)
	end)
	it("kill switch overrides everyone, testers included", function()
		local ok, message = Ch15.canStartTrade({ trading = true }, flags, { 42 }, 1)
		expect(ok).toBe(false)
		expect(message ~= nil).toBe(true)
		local everyone = { trading = { enabled = true } }
		expect((Ch15.canStartTrade({ trading = true }, everyone, { 1, 2 }, 1))).toBe(false)
		expect((Ch15.canStartTrade({}, everyone, { 1, 2 }, 1))).toBe(true)
	end)
	it("is off when there is no flag at all", function()
		expect((Ch15.canStartTrade(nil, nil, { 1 }, 1))).toBe(false)
	end)
end)

describe("Exercise 15.5 invite versions", function()
	it("decodes both formats", function()
		expect((Ch15.decodeInvite({ squad = "s1", from = 99 }))).toEqual({ squadId = "s1", fromUserId = 99 })
		expect((Ch15.decodeInvite({ v = 2, squadId = "s2", fromUserId = 5, expiresAt = 1700 }))).toEqual({ squadId = "s2", fromUserId = 5, expiresAt = 1700 })
	end)
	it("rejects anything else", function()
		for _, bad in { "text", { v = 3, squadId = "x", fromUserId = 1, expiresAt = 1 }, { squad = "x" }, { v = 2, squad = "x", from = 1 }, { squad = "x", from = 1, extra = true } } do
			local value, err = Ch15.decodeInvite(bad)
			expect(value).toBe(nil)
			expect(err ~= nil).toBe(true)
		end
	end)
end)
Spec.run()
```

### Chapter 16

All five exercises were run as tests and pass. For Exercise 16.2, `EconomySim` gained an optional `onEvent` callback that reports every coin created or destroyed, exactly as the server would log economy events. The solution functions:

```luau
--!strict
-- Solutions to Exercises 16.1 to 16.5. Runs in any Luau.
local ABTest = require("./ABTest")
local EconomySim = require("./EconomySim")
local Rng = require("./Rng")

local Ch16 = {}

-- 16.1: shop funnel steps from raw shop actions.
local STEPS = { open = 1, view = 2, select = 3, confirm = 4, purchased = 5 }
local NAMES = { "Open", "View", "Select", "Confirm", "Purchased" }

export type Step = { sessionId: string, step: number, stepName: string }

function Ch16.shopFunnel(actions: { string }, newId: () -> string): { Step }
	local out = {}
	local sessionId: string? = nil
	local logged: { [number]: boolean } = {}
	for _, action in actions do
		if action == "open" then
			sessionId = newId()
			logged = {}
		end
		if action == "close" then
			sessionId = nil
		elseif sessionId ~= nil then
			local step = STEPS[action]
			if step and not logged[step] then
				logged[step] = true
				table.insert(out, { sessionId = sessionId, step = step, stepName = NAMES[step] })
			end
		end
	end
	return out
end

-- 16.2: totals per transaction type and the overall sink/faucet ratio.
export type EconomyEvent = { flow: "Source" | "Sink", amount: number, transactionType: string }

function Ch16.summarize(events: { EconomyEvent }): ({ [string]: number }, number, number, number)
	local byType: { [string]: number } = {}
	local sources, sinks = 0, 0
	for _, e in events do
		byType[e.transactionType] = (byType[e.transactionType] or 0) + e.amount
		if e.flow == "Source" then
			sources += e.amount
		else
			sinks += e.amount
		end
	end
	return byType, sources, sinks, if sources > 0 then sinks / sources else 0
end

-- 16.3: false-positive rate with and without peeking.
function Ch16.peekingRate(trials: number, rate: number, step: number, maxN: number, seed: number): (number, number)
	local rng = Rng.new(seed)
	local peekWins, endWins = 0, 0
	for _ = 1, trials do
		local a, b, n = 0, 0, 0
		local stopped = false
		while n < maxN do
			for _ = 1, step do
				if rng:next() < rate then a += 1 end
				if rng:next() < rate then b += 1 end
			end
			n += step
			if not stopped and ABTest.twoProportion(a, n, b, n).p < 0.05 then
				stopped = true
			end
		end
		if stopped then peekWins += 1 end
		if ABTest.twoProportion(a, n, b, n).p < 0.05 then endWins += 1 end
	end
	return peekWins / trials, endWins / trials
end

-- 16.4: bootstrap 95% confidence interval for the mean.
function Ch16.bootstrapMean(values: { number }, resamples: number, rng: Rng.Rng): (number, number, number)
	local n = #values
	local total = 0
	for _, v in values do total += v end
	local means = table.create(resamples, 0)
	for r = 1, resamples do
		local sum = 0
		for _ = 1, n do
			sum += values[rng:int(1, n)]
		end
		means[r] = sum / n
	end
	table.sort(means)
	local lowIndex = math.max(1, math.floor(0.025 * resamples))
	local highIndex = math.ceil(0.975 * resamples)
	return total / n, means[lowIndex], means[highIndex]
end

-- 16.5: search prestige settings that keep day-90 medians within 20% of day 45.
export type Setting = { base: number, growth: number, day45: number, day90: number, ratio: number }

function Ch16.tunePrestige(baseConfig: EconomySim.Config, bases: { number }, growths: { number }, seed: number): { Setting }
	local good = {}
	for _, base in bases do
		for _, growth in growths do
			local config = table.clone(baseConfig)
			config.prestigeCost = function(tier: number): number
				return math.floor(base * growth ^ tier)
			end
			local days = EconomySim.run(config, seed)
			local d45, d90 = days[45].medianCoins, days[90].medianCoins
			if math.abs(d90 - d45) <= 0.2 * d45 then
				table.insert(good, { base = base, growth = growth, day45 = d45, day90 = d90, ratio = days[90].destroyed / days[90].created })
			end
		end
	end
	return good
end

return Ch16
```

**Exercise 16.1: Shop funnel.** Each `open` starts a new visit with a new session id (in the game, `HttpService:GenerateGUID(false)`; in the test, a counter), and `close` ends it. Within a visit each step is logged at most once, so viewing three items is one "View" step, and skipping "Select" (buying straight from the item card) simply leaves that step out. Actions outside a visit, such as a stray `view` after `close`, are ignored. The funnel dashboard then shows, per visit, how far players get.

**Exercise 16.2: Economy dashboard from logs.** Summing the logged events gives exactly the simulation's own totals: over 60 days, 200 players created 8,446,240 coins and destroyed 6,295,578 (upgrades 5,450,954, repairs 844,624), a sink-to-faucet ratio of 0.75. The point of the exercise is the check itself: if the numbers you log and the numbers your game state implies ever disagree, the logging is wrong, and decisions made from the dashboard will be too. Rift Raiders runs a similar comparison in a nightly job against a sample of real profiles.

**Exercise 16.3: The cost of peeking.** In 400 A/A tests checked after every 500 players per group up to 5,000, stopping at the first p < 0.05 declared a winner **17.2 percent** of the time, against **4.0 percent** when checking once at the end. Ten looks more than quadrupled the false-positive rate. If you must watch a test as it runs, use a method designed for it (sequential tests with adjusted thresholds), or only watch the guard metrics for harm.

**Exercise 16.4: Revenue per player with uncertainty.** In a simulated population of 2,000 players where 3 percent pay (most 80 Robux, a fifth of payers 800), the mean is 7.28 Robux per player and the bootstrap 95 percent interval runs from 4.40 to 10.32. The interval is wider than the mean is large, which is typical of revenue: a handful of big spenders more or less moves the average a lot. That is why revenue A/B tests need far larger groups than conversion tests, and why Rift Raiders compares the share of paying players (a proportion, Section 16.4's test) alongside the average.

**Exercise 16.5: Tune the prestige sink.** Searching base prices of 2,000 to 20,000 and growth factors of 1.05 to 1.3 found two settings that keep the day-90 median balance within 20 percent of day 45: base 2,000 with growth 1.15 (2,996 to 3,183 coins) and base 5,000 with growth 1.05 (3,470 to 3,140). Both bring the sink-to-faucet ratio to about 1. The first is the better choice: cheap early tiers give newly maxed players something to buy straight away, and the steeper growth keeps the top tiers meaningful for long-time players, while a growth of 1.05 makes tiers so similar in price that they stop feeling like progress. The chapter's setting (5,000 and 1.15) lets balances grow by a third, which is acceptable but drifts.

```luau
local Spec = require("./Spec")
local Ch16 = require("./sol/Ch16")
local EconomySim = require("./EconomySim")
local Rng = require("./Rng")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

local function ids()
	local n = 0
	return function()
		n += 1
		return "visit" .. n
	end
end

describe("Exercise 16.1 shop funnel", function()
	it("logs each step once per visit, allows skipped steps", function()
		local steps = Ch16.shopFunnel({ "open", "view", "view", "confirm", "purchased", "close" }, ids())
		local names = {}
		for _, s in steps do
			table.insert(names, s.sessionId .. ":" .. s.step)
		end
		expect(names).toEqual({ "visit1:1", "visit1:2", "visit1:4", "visit1:5" })
	end)
	it("gives a second visit its own session", function()
		local steps = Ch16.shopFunnel({ "open", "view", "close", "view", "open", "view", "select", "close" }, ids())
		expect(#steps).toBe(5)
		expect(steps[3].sessionId).toBe("visit2")
		expect(steps[5].stepName).toBe("Select")
	end)
end)

describe("Exercise 16.2 dashboard from events", function()
	it("matches the simulation's own totals", function()
		local events = {}
		local config = {
			players = 200, days = 60, maxRiftsPerDay = 6,
			reward = function(level) return 100 + 20 * level end,
			repairFee = 0.1,
			upgradeCost = function(level) return math.floor(500 * 1.35 ^ level) end,
			maxLevel = 10,
			onEvent = function(flow, amount, transactionType)
				table.insert(events, { flow = flow, amount = amount, transactionType = transactionType })
			end,
		}
		local days = EconomySim.run(config, 5)
		local created, destroyed = 0, 0
		for _, d in days do
			created += d.created
			destroyed += d.destroyed
		end
		local byType, sources, sinks, ratio = Ch16.summarize(events)
		expect(sources).toBe(created)
		expect(sinks).toBe(destroyed)
		expect(byType.Repair + byType.Upgrade).toBe(destroyed)
		print(string.format("    60 days: %d created, %d destroyed, ratio %.2f, upgrades %d, repairs %d", sources, sinks, ratio, byType.Upgrade, byType.Repair))
	end)
end)

describe("Exercise 16.3 peeking", function()
	it("peeking inflates false positives", function()
		local peek, once = Ch16.peekingRate(400, 0.10, 500, 5000, 21)
		print(string.format("    stop at first p<0.05 over 10 looks: %.1f%%; one look at the end: %.1f%%", peek * 100, once * 100))
		expect(peek).toBeGreaterThan(once * 2)
		expect(once).toBeLessThan(0.09)
	end)
end)

describe("Exercise 16.4 bootstrap", function()
	it("gives a wide interval for a skewed revenue population", function()
		local rng = Rng.new(4)
		local spend = {}
		for i = 1, 2000 do
			if rng:next() < 0.03 then
				-- most payers spend a little, a few spend a lot
				spend[i] = if rng:next() < 0.8 then 80 else 800
			else
				spend[i] = 0
			end
		end
		local mean, low, high = Ch16.bootstrapMean(spend, 2000, Rng.new(5))
		print(string.format("    mean %.2f Robux per player, 95%% interval %.2f to %.2f", mean, low, high))
		expect(low < mean and mean < high).toBe(true)
		expect((high - low) / mean).toBeGreaterThan(0.5)
	end)
end)

describe("Exercise 16.5 prestige tuning", function()
	it("finds settings that hold balances steady", function()
		local base = {
			players = 1000, days = 90, maxRiftsPerDay = 6,
			reward = function(level) return 100 + 20 * level end,
			repairFee = 0.1,
			upgradeCost = function(level) return math.floor(500 * 1.35 ^ level) end,
			maxLevel = 10,
		}
		local good = Ch16.tunePrestige(base, { 2000, 5000, 10000, 20000 }, { 1.05, 1.15, 1.3 }, 7)
		for _, g in good do
			print(string.format("    base %d growth %.2f: day 45 %d, day 90 %d, sink/faucet %.2f", g.base, g.growth, g.day45, g.day90, g.ratio))
		end
		expect(#good >= 2).toBe(true)
	end)
end)

Spec.run()
```

### Chapter 17

All five exercises were run as tests and pass. Exercises 17.2 and 17.3 are implemented as the `followGraph`, `wander` and `interest` options of `RiftSim` (listed in Section 17.3); the other solution functions:

```luau
--!strict
-- Solutions to Exercises 17.1 and 17.5 (17.2 to 17.4 are options of RiftSim
-- and tests). Runs in any Luau.
local Ch17 = {}

type Entry = { name: string, dependencies: { string } }

-- 17.1: differences between the manifest and what each module declares.
function Ch17.manifestDrift(manifest: { Entry }, declared: { [string]: { string } }): { string }
	local problems = {}
	local listed: { [string]: { string } } = {}
	for _, entry in manifest do
		listed[entry.name] = entry.dependencies
	end
	local names = {}
	for name in listed do table.insert(names, name) end
	for name in declared do
		if listed[name] == nil then table.insert(names, name) end
	end
	table.sort(names)
	for _, name in names do
		local a, b = listed[name], declared[name]
		if a == nil then
			table.insert(problems, name .. ": module exists but is missing from the manifest")
		elseif b == nil then
			table.insert(problems, name .. ": in the manifest but no module declares it")
		else
			local sa, sb = table.clone(a), table.clone(b)
			table.sort(sa)
			table.sort(sb)
			local ja, jb = table.concat(sa, ", "), table.concat(sb, ", ")
			if ja ~= jb then
				table.insert(problems, name .. ": manifest says {" .. ja .. "}, module says {" .. jb .. "}")
			end
		end
	end
	return problems
end

-- 17.5: the release gate.
export type PipelineResults = {
	testsPassed: boolean,
	smokeTestPassed: boolean,
	playTestSignedOff: boolean,
	newFlags: { [string]: { enabled: boolean, rollout: number? } }, -- flags added in this release
	buildTag: string?,
}

function Ch17.gate(r: PipelineResults): (boolean, { string })
	local reasons = {}
	if not r.testsPassed then table.insert(reasons, "tests failed") end
	if not r.smokeTestPassed then table.insert(reasons, "smoke test in the test experience failed") end
	if not r.playTestSignedOff then table.insert(reasons, "play test not signed off") end
	if r.buildTag == nil or r.buildTag == "" then table.insert(reasons, "build is not tagged, so it cannot be republished") end
	local flagNames = {}
	for name in r.newFlags do table.insert(flagNames, name) end
	table.sort(flagNames)
	for _, name in flagNames do
		local flag = r.newFlags[name]
		if flag.enabled and (flag.rollout or 100) > 0 then
			table.insert(reasons, "new flag '" .. name .. "' is on by default; ship it off and roll out in stages")
		end
	end
	return #reasons == 0, reasons
end

return Ch17
```

**Exercise 17.1: Manifest drift check.** The check reports three kinds of drift, in name order: a service whose dependencies differ (the lists are sorted before comparing, so order does not matter), a module missing from the manifest, and a manifest entry with no module. In the real pipeline a Lune script collects `declared` by reading each `*Service.luau` file under `src/server/Services` and taking the `dependencies` table from the returned service, and the check runs in CI next to the boot-order test.

**Exercise 17.2: Smarter squad.** With `followGraph`, a player with no drone in range does a breadth-first search over the room graph from its current room to the nearest room that still has drones, then walks from room centre to room centre along that path. Over the same 20 seeds every rift is still cleared with one kill per drone, but the median clear time rises from 101.9 to 149.9 seconds. That is the right direction: the straight-line squad walks through walls, so its times were optimistic. If clear times feed rift tuning (Chapter 16's economy depends on rifts per hour), measure them with the movement that respects the map.

**Exercise 17.3: Moving drones and bandwidth.** Averaged over five seeds, per client:

| Case | First snapshot | Average delta |
| --- | --- | --- |
| Sleeping drones stay still | 516 B | 8 B |
| Sleeping drones wander | 516 B | 171 B |
| Wandering, 150-stud interest radius | 202 B | 58 B |

Movement is what costs bandwidth: once every drone moves a little, every delta carries every position, and the average delta grows twentyfold. Interest management cuts it by about two thirds, because a client only hears about the drones near it. At 20 snapshots a second, 171 bytes is about 3.4 KB/s per client and 58 bytes about 1.2 KB/s, both comfortable, but the gap grows with drone count; a rift with ten times the drones would need interest management to stay within budget.

**Exercise 17.4: Crash in the middle.** If the server crashes after `claim` but before the save, the claim existed only in memory and was lost with it. The next server loads the last saved data, which has neither the coins nor the rift id, so the retried claim succeeds and is saved, and a further retry is refused. The player gets the reward exactly once. This is correct because the reward and the record that it was granted are written **together** in the same save: they can only be lost together, never one without the other. The bug to avoid is storing "rift granted" somewhere separate (a memory store, a second data store key), where one write can succeed while the other fails.

**Exercise 17.5: Release gate.** The gate collects every reason before answering, so a failed run shows the whole list at once rather than one problem per retry. The key rule is the last one: a new flag that defaults to on is refused even when everything else is green, because it would switch a feature on for every player the moment the build is published, skipping the staged rollout from Chapter 15. An untagged build is refused too, because it could not be republished for a rollback.

```luau
local Spec = require("./Spec")
local Ch17 = require("./sol/Ch17")
local RiftSim = require("./RiftSim")
local ProfileStore = require("./ProfileStore")
local FakeDataStore = require("./FakeDataStore")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

local function options(extra)
	local o = {
		layout = { size = 400, rooms = 18, minRoom = 20, maxRoom = 50, gap = 8, loopChance = 0.25 },
		squad = 4, dronesPerRoom = 3, playerDps = 40, range = 30, playerSpeed = 16, timeLimit = 600, coinsPerKill = 10,
		loot = { drone = { { weight = 80, item = "Scrap", min = 1, max = 3 }, { weight = 18, item = "Crystal" }, { weight = 2, item = "RiftCore" } } },
	}
	for k, v in extra do o[k] = v end
	return o
end

local function median(list)
	local s = table.clone(list)
	table.sort(s)
	return (s[10] + s[11]) / 2
end

describe("Exercise 17.1 manifest drift", function()
	it("reports each kind of drift", function()
		local manifest = {
			{ name = "A", dependencies = { "B" } },
			{ name = "B", dependencies = {} },
			{ name = "Old", dependencies = {} },
		}
		local declared = { A = { "B", "C" }, B = {}, C = {} }
		expect(Ch17.manifestDrift(manifest, declared)).toEqual({
			"A: manifest says {B}, module says {B, C}",
			"C: module exists but is missing from the manifest",
			"Old: in the manifest but no module declares it",
		})
		expect(#Ch17.manifestDrift(manifest, { A = { "B" }, B = {}, Old = {} })).toBe(0)
	end)
end)

describe("Exercise 17.2 following the room graph", function()
	it("clears every rift and compares clear times", function()
		local straight, graph = {}, {}
		for seed = 1, 20 do
			local a = RiftSim.run(seed * 7919, options({}))
			local b = RiftSim.run(seed * 7919, options({ followGraph = true }))
			expect(b.cleared).toBe(true)
			expect(b.kills).toBe(b.drones)
			table.insert(straight, a.seconds)
			table.insert(graph, b.seconds)
		end
		print(string.format("    median clear time: straight lines %.1f s, room graph %.1f s", median(straight), median(graph)))
	end)
end)

describe("Exercise 17.3 wandering drones and interest", function()
	it("measures delta sizes", function()
		local rows = {}
		for _, case in { { "asleep", {} }, { "wandering", { wander = true } }, { "wandering + 150-stud interest", { wander = true, interest = 150 } } } do
			local total, full = 0, 0
			for seed = 1, 5 do
				local r = RiftSim.run(seed * 7919, options(case[2]))
				expect(r.cleared).toBe(true)
				total += r.deltaBytes
				full += r.fullBytes
			end
			table.insert(rows, string.format("%s: first %d B, deltas %d B", case[1], full // 5, total // 5))
		end
		for _, row in rows do print("    " .. row) end
	end)
end)

describe("Exercise 17.4 crash between claim and save", function()
	it("grants the reward exactly once on the next server", function()
		local t = 1000
		local clock = { now = function() return t end }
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
		local store = FakeDataStore.new()
		local a = ProfileStore.new(store, clock, "server-a", storeOptions())
		local pa = a:load("user_1").profile
		expect(a:save(pa)).toBe(true) -- an autosave before the rift
		expect(RiftSim.claim(pa.data, "rift-9", 120, { Scrap = 4 })).toBe(true)
		-- server-a crashes here: the claim was only in memory
		t += 1801
		local b = ProfileStore.new(store, clock, "server-b", storeOptions())
		local pb = b:load("user_1").profile
		expect(pb.data.coins).toBe(0)
		expect(RiftSim.claim(pb.data, "rift-9", 120, { Scrap = 4 })).toBe(true)
		expect(b:save(pb)).toBe(true)
		expect(RiftSim.claim(pb.data, "rift-9", 120, { Scrap = 4 })).toBe(false)
		expect(store:peek("user_1").data.coins).toBe(120)
		expect(store:peek("user_1").data.items.Scrap).toBe(4)
	end)
end)

describe("Exercise 17.5 release gate", function()
	it("passes a clean run", function()
		local ok, reasons = Ch17.gate({ testsPassed = true, smokeTestPassed = true, playTestSignedOff = true, newFlags = { newHud = { enabled = true, rollout = 0 } }, buildTag = "build-142" })
		expect(ok).toBe(true)
		expect(#reasons).toBe(0)
	end)
	it("blocks a flag that defaults to on, even with green tests", function()
		local ok, reasons = Ch17.gate({ testsPassed = true, smokeTestPassed = true, playTestSignedOff = true, newFlags = { crafting2 = { enabled = true } }, buildTag = "build-143" })
		expect(ok).toBe(false)
		expect(reasons).toEqual({ "new flag 'crafting2' is on by default; ship it off and roll out in stages" })
	end)
	it("lists every reason at once", function()
		local ok, reasons = Ch17.gate({ testsPassed = false, smokeTestPassed = false, playTestSignedOff = false, newFlags = {}, buildTag = nil })
		expect(ok).toBe(false)
		expect(#reasons).toBe(4)
	end)
end)

Spec.run()
```

## Appendix B: Glossary

Terms the first book already defined (service, RemoteEvent, ModuleScript and so on) are not repeated. The chapter where a term is explained is in brackets.

| Term | Meaning |
| --- | --- |
| **A/A test** | An experiment where both groups get the same thing; any "significant" result is a false positive. Used to test the experiment pipeline itself. (16) |
| **A/B test** | Showing two versions to two random groups and comparing an outcome. (16) |
| **Actor** | An instance whose scripts can run in parallel with other actors' scripts. (12) |
| **Archetype** | In some ECS designs, the set of component types an entity has; entities with the same set are stored together. (5) |
| **Authority (server)** | The rule that the server's simulation decides what really happened. The server authority model makes the engine enforce it. (7) |
| **Baseline** | The last snapshot a client confirmed receiving; deltas are encoded against it. (6) |
| **Bootstrap** | Estimating uncertainty by resampling the data with replacement many times. (16) |
| **Bucket** | A stable number from 0 to 99 derived from a player's user id and a salt, used for rollouts and test groups. (15) |
| **Component** | A piece of data attached to an entity in an ECS, such as Position or Health. (5) |
| **Confidence interval** | A range that, by a stated method, contains the true value in a stated share of repeated experiments (95 percent here). (16) |
| **Delta** | An encoding of only what changed since a baseline. (6) |
| **Deferred signals** | The engine mode in which event handlers run at defined points rather than immediately. (3, 7) |
| **Dependency injection** | Giving a module the things it uses (a data store, a clock) instead of letting it fetch them, so tests can pass fakes. (2) |
| **ECS** | Entity component system: entities are ids, components are data, systems are functions over entities with certain components. (5) |
| **End-to-end test** | A test that runs many systems together through a whole session, such as a full rift. (17) |
| **Envelope** | A wrapper around a cross-server message carrying its version, sender and time. (10) |
| **Experience config** | A server-side setting edited on the Creator Dashboard and read with `ConfigService`, changeable without a release. (15) |
| **Extrapolation** | Guessing an entity's position past the newest snapshot; used only briefly when snapshots are late. (8) |
| **Fake** | A working, simplified replacement for a dependency in tests, such as an in-memory data store. (4) |
| **Faucet** | Anything that adds currency to the economy. (16) |
| **Feature flag** | A setting that turns a feature on or off for some or all players. (15) |
| **Functional core, imperative shell** | Keeping decisions in pure functions and side effects in a thin outer layer. (2) |
| **Funnel** | A sequence of steps (open shop, view, buy) measured by how many players reach each. (16) |
| **Golden test** | A test that compares output with a saved, reviewed result. (4, 6) |
| **Idempotent** | Safe to do twice: the second time has no further effect. (9, 16, 17) |
| **Interest management** | Sending each client only the entities relevant to it, usually those nearby. (6) |
| **Interpolation** | Showing remote entities slightly in the past, blending between two received snapshots. (8) |
| **Kill switch** | A flag that turns off one risky system immediately. (15) |
| **Lag compensation** | Checking a hit against where targets were when the shooter fired, not where they are now. (7) |
| **Lease** | A lock with an expiry, so a crashed holder cannot hold it forever. (10) |
| **Ledger** | An append-only record of a multi-step operation, used to finish or undo it after a crash. (9) |
| **LPT** | Longest processing time first: a simple, good way to balance jobs across workers. (12) |
| **Migration** | A function that upgrades saved data from one schema version to the next. (9) |
| **Mock** | A test double that records calls so a test can check them. Prefer fakes where possible. (4) |
| **p-value** | How often a difference at least this large would appear by chance if there were no real effect. (16) |
| **Partition** | One shard of a memory store's data, with its own throughput limit. (10) |
| **Pity** | Bad-luck protection that raises the chance of a rare drop after misses. (14) |
| **Poisson disk sampling** | Placing points randomly but no closer than a minimum distance. (14) |
| **Power** | The chance an experiment detects a real effect of a given size. (16) |
| **Prediction** | The client applying its own input immediately instead of waiting for the server. (8) |
| **Prestige** | An endless, escalating sink for players who have finished progression. (16) |
| **Property-based testing** | Testing that a rule holds for many generated inputs, then shrinking a failing input to the smallest. (4) |
| **Quantization** | Rounding values to a fixed precision so they take fewer bits. (6) |
| **Reconciliation** | Correcting a predicted state to the server's, then replaying unacknowledged inputs. (8) |
| **Require-by-string** | Requiring modules by relative path (`./Foo`, `@self/Bar`) instead of instance paths. (3) |
| **Rollback** | Republishing the previous build to undo a bad release. (15, 17) |
| **Rollout** | The share of players a feature is on for; grown in stages. (15) |
| **Salt** | A string mixed into a hash so different flags or tests get independent groups. (15) |
| **Seed** | The number a deterministic generator starts from; the same seed gives the same output. (4, 14) |
| **Session lock** | A marker in saved data saying which server currently owns a profile. (9) |
| **Shrinking** | Reducing a failing generated input to a minimal one. (4) |
| **Sink** | Anything that removes currency from the economy. (16) |
| **Snapshot** | The state of many entities at one tick, as sent to clients. (6) |
| **Soft shutdown** | Moving players off an old server to new ones without kicking them out of the game. (15) |
| **Sparse set** | A data structure with a dense array of values and an index from ids, giving fast add, remove and iteration. (5) |
| **Spatial hash** | A grid of buckets for finding nearby things quickly. (6) |
| **Staged config** | A config edit visible only in Studio play tests until published. (15) |
| **Thread safety level** | How safely an API can be called from parallel Luau: Unsafe, Read Parallel, Local Safe or Safe. (12) |
| **Tick** | One fixed step of simulation. (7, 8) |
| **Time slicing** | Spreading work across frames so no single frame takes too long. (11) |
| **Varint** | An integer encoding that uses fewer bytes for small numbers. (6) |
| **Virtualization (UI)** | Creating only the list rows that are visible. (13) |

## Appendix C: References and how the examples were checked

### How the code in this book was checked

- **Pure modules ran.** Every module marked "Runs in any Luau" was run on the open-source Luau virtual machine (Luau 0.663, embedded in a small Rust runner through the `mlua` crate, in a sandboxed global environment like Roblox's). The final run of the whole suite: **217 tests in 36 test files, all passing**, taking about 45 seconds; 119 of those tests are the chapters' unit tests and run in under four seconds. Every `luau` code block in the book (155 of them) was also compiled to check its syntax.
- **Benchmarks were measured,** on one Linux machine in December 2026, with the method in Chapter 11. Absolute times will differ on your hardware and in the Roblox client; the ratios are what to take away.
- **Engine code was not run in Studio.** Listings marked "Studio" were written against the documentation pages below as they stood in December 2026 and checked API by API, but not executed inside Roblox. Before relying on one, check it against the current reference, especially for features that were recent in 2026 (the server authority model, experience configs, require-by-string aliases, memory store hash maps and the Open Cloud Luau execution API).
- **Statistics were checked independently.** The A/B sample-size formula and normal distribution values were compared with Python's `statistics.NormalDist`; the Mulberry32 random generator was compared with a Python implementation of the same algorithm.

### Roblox documentation (create.roblox.com)

Language and libraries:
- Luau overview: https://create.roblox.com/docs/luau
- Luau globals: https://create.roblox.com/docs/reference/engine/globals/LuaGlobals
- buffer library: https://create.roblox.com/docs/reference/engine/libraries/buffer
- ModuleScripts and require: https://create.roblox.com/docs/scripting/scripts/modulescripts
- Deferred events: https://create.roblox.com/docs/scripting/events/deferred
- Remote events and callbacks: https://create.roblox.com/docs/scripting/events/remote
- UnreliableRemoteEvent: https://create.roblox.com/docs/reference/engine/classes/UnreliableRemoteEvent

Simulation, security and input:
- Server authority: https://create.roblox.com/docs/projects/server-authority
- Input action system: https://create.roblox.com/docs/input/input-action-system
- Parallel Luau: https://create.roblox.com/docs/scripting/multithreading

Data and cross-server:
- Data stores: https://create.roblox.com/docs/cloud-services/data-stores
- Data store error codes and limits: https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits
- Data store versioning, listing and caching: https://create.roblox.com/docs/cloud-services/data-stores/versioning-listing-and-caching
- Memory stores: https://create.roblox.com/docs/cloud-services/memory-stores
- Memory store hash map: https://create.roblox.com/docs/cloud-services/memory-stores/hash-map
- Memory store queue: https://create.roblox.com/docs/cloud-services/memory-stores/queue
- Memory store best practices: https://create.roblox.com/docs/cloud-services/memory-stores/best-practices
- MemoryStoreService: https://create.roblox.com/docs/reference/engine/classes/MemoryStoreService
- MessagingService: https://create.roblox.com/docs/reference/engine/classes/MessagingService
- Teleporting between places: https://create.roblox.com/docs/projects/teleport

Performance:
- MicroProfiler: https://create.roblox.com/docs/performance-optimization/microprofiler
- MicroProfiler walkthrough: https://create.roblox.com/docs/performance-optimization/microprofiler/use-microprofiler
- Script Profiler: https://create.roblox.com/docs/studio/optimization/scriptprofiler
- Improve performance: https://create.roblox.com/docs/performance-optimization/improve

Live operations, analytics and monetization:
- Experience configs: https://create.roblox.com/docs/production/configs
- AnalyticsService: https://create.roblox.com/docs/reference/engine/classes/AnalyticsService
- Economy events: https://create.roblox.com/docs/production/analytics/economy-events
- Custom fields: https://create.roblox.com/docs/production/analytics/custom-fields
- Subscriptions: https://create.roblox.com/docs/production/monetization/subscriptions
- MarketplaceService: https://create.roblox.com/docs/reference/engine/classes/MarketplaceService
- Developer products: https://create.roblox.com/docs/production/monetization/developer-products
- Paid random items: https://create.roblox.com/docs/production/monetization/paid-random-items
- Text filtering: https://create.roblox.com/docs/ui/text-filtering

Open Cloud:
- Places (including place publishing): https://create.roblox.com/docs/cloud/reference/features/places
- Luau execution: https://create.roblox.com/docs/cloud/reference/features/luau-execution

### Language and tools

- Luau source code and tests: https://github.com/luau-lang/luau
- Luau RFCs: https://github.com/luau-lang/rfcs
- Luau syntax reference: https://luau.org/syntax/
- Announcement of the new type solver's general release: https://devforum.roblox.com/t/general-release-luau%E2%80%99s-new-type-solver/4084991
- Rojo: https://github.com/rojo-rbx/rojo
- Rokit: https://github.com/rojo-rbx/rokit
- Wally: https://github.com/UpliftGames/wally
- StyLua: https://github.com/JohnnyMorganz/StyLua
- Selene: https://github.com/Kampfkarren/selene
- luau-lsp: https://github.com/JohnnyMorganz/luau-lsp
- Lune: https://github.com/lune-org/lune
- Jest-Lua: https://github.com/jsdotlua/jest-lua
- React-lua: https://github.com/jsdotlua/react-lua
- Fusion 0.3: https://elttob.uk/Fusion/0.3/
- ProfileStore: https://madstudioroblox.github.io/ProfileStore/api
- jecs: https://github.com/Ukendio/jecs
- Zap: https://github.com/red-blox/zap
- mlua (used to run the tests): https://github.com/mlua-rs/mlua

### Algorithms

- Longest processing time first scheduling: R. L. Graham, "Bounds on Multiprocessing Timing Anomalies", *SIAM Journal on Applied Mathematics* 17(2), 1969.
- Poisson disk sampling: R. Bridson, "Fast Poisson Disk Sampling in Arbitrary Dimensions", SIGGRAPH 2007 sketches.
- Normal distribution approximation: M. Abramowitz and I. A. Stegun, *Handbook of Mathematical Functions*, 1964, formula 7.1.26.
- Client prediction and lag compensation: Y. W. Bernier, "Latency Compensating Methods in Client/Server In-game Protocol Design and Optimization", Game Developers Conference, 2001.
- Peeking at A/B tests: R. Johari, P. Koomen, L. Pekelis and D. Walsh, "Always Valid Inference: Bringing Sequential Analysis to A/B Testing", *Operations Research* 70(3), 2022.
