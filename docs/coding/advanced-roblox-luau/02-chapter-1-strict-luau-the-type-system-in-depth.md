# Chapter 1: Strict Luau: the type system in depth


Types are how a team of five keeps a codebase of 300 modules honest. Chapter 3 of the first book taught the type system as a tool for catching typos. This chapter treats it as a design tool: you will model a game's rules so that impossible states cannot be written down, check exhaustively that every case is handled, derive types from other types with type functions, and connect static types to runtime validation so that data from the network or a DataStore is checked once, at the edge, and trusted everywhere after.

By the end of the chapter you will have two modules Rift Raiders uses everywhere: `Result`, a typed way to return success or failure, and `Check`, a set of composable validators that turn untrusted data into typed values with exact error messages.

## 1.1 Why strict mode pays for itself in a large game

In a small game, a wrong field name shows up the first time you press Play. In a large one, the code that reads `profile.Inventory` might run only when a player opens a crate during a weekend event, three weeks after someone renamed the field to `profile.Items`. Strict mode finds that mismatch the moment it is typed, in every file that touches it.

The costs are real too. Strict code takes longer to write, some patterns that are easy in plain Lua need a cast or a redesign, and a team that half-adopts types gets the costs without the benefits. The rule that works is simple:

- **Every new module starts with `--!strict`.** No exceptions for "quick" scripts; quick scripts become permanent.
- **Shared types live in one place per domain** (Section 1.9), so a rename is one edit.
- **Untrusted data is checked at the edge and typed after that** (Section 1.8). Inside the codebase, no function re-checks types the analyzer already proved.
- **`any` is a decision, not a default.** Each use gets a comment saying why.

## 1.2 The new type solver in practice

Roblox's type checker was rewritten between 2023 and 2025. The new solver became the default in 2025 and is what Studio and `luau-lsp` use today. For most code the difference is invisible. Where you notice it:

- **Refinement is more precise.** After `if typeof(x) == "string" then`, the new solver narrows `x` in more places, including inside closures created in that branch and after early returns.
- **Inference of locals is broader.** A local initialised with `nil` and assigned later gets the union of everything assigned to it, rather than being stuck as `nil`.
- **Type functions exist.** Built-in ones such as `keyof<T>` and `index<T, K>` (Section 1.5) and user-defined ones written in Luau itself (Section 1.6).
- **Read-only and write-only properties exist** (Section 1.4).
- **Some old casts become errors.** The old solver accepted a few unsound casts. If a cast from the old days now fails, the usual fix is to cast through `any`, which makes the escape hatch visible.

A practical habit: when an error message surprises you, hover over the variable in the script editor (or in VS Code with `luau-lsp`) to see the type the solver inferred. Most confusing errors come from an inferred type that is wider or narrower than you assumed, not from the line the error points at.

## 1.3 Modelling states that cannot be wrong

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

### Exhaustive handling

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

## 1.4 Read-only and write-only properties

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

## 1.5 Built-in type functions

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

## 1.6 User-defined type functions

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

## 1.7 Typing classes in the new solver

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

## 1.8 Types at the edge: validating untrusted data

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

## 1.9 Errors as values: the Result type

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

## 1.10 Where shared types live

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

## 1.11 Project-wide type settings with `.luaurc`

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

## 1.12 Reading hard type errors

Strict mode produces long error messages. A method that works on all of them:

1. **Read the last line first.** Long messages usually say "type A could not be converted into type B" and then explain why, deepest reason last. The last line names the actual field or argument.
2. **Hover over both sides.** Check what the solver inferred for each. Often a table literal was inferred with a wider type than you meant, such as `string` instead of `"active"`.
3. **Annotate the local.** Writing `local state: Active = { ... }` moves the error to the exact field that does not match, instead of to a distant call.
4. **Shrink the case.** Copy the failing code into a new script and cut until the error disappears. The last thing cut is the cause.
5. **Cast at boundaries only.** If you must use `:: any`, do it where untrusted data enters, next to the runtime check that makes it safe.

Two errors you will meet often:

- *"Type 'string' could not be converted into '"active" | "ended"'"*: a string was inferred where a singleton was needed. Annotate the table or the field.
- *"Key 'x' not found in table"* on a union: you accessed a field that exists on only some variants. Refine first with an `if` on the tag.

## 1.13 Native code and types

Luau can compile functions to native machine code. A script opts in with `--!native` at the top, or a single function with the `@native` attribute. Native code runs faster for numeric and buffer-heavy work, and type annotations help it: a parameter annotated `vector`, `buffer` or `number` lets the compiler generate specialised code instead of checking types at runtime. Chapter 11 measures when this matters and when it does not. The short version: native code helps tight loops over numbers, such as noise generation or physics maths, and does little for code that mostly calls engine APIs.

## 1.14 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| A state table where every field is optional | Every reader must check every field; impossible combinations get written | Tagged union with one variant per state (Section 1.3) |
| Trusting a remote argument because it is annotated | Annotations on `OnServerEvent` parameters are not checked at runtime | Type the parameter `unknown`, validate with `Check`, then use the typed result |
| Accepting `NaN` | Comparisons with `NaN` are always false, so `count > 0` and `count <= max` both fail and checks are bypassed | Reject non-finite numbers at the edge |
| `:: any` scattered through gameplay code | Type errors are hidden, not fixed | Cast only at boundaries, next to a runtime check |
| Shared types that include server-only fields | Clients learn about server internals; refactors leak across the boundary | Separate shared, server and payload types |
| Clever type functions nobody can read | The next person deletes or breaks them | Keep each short, commented and covered by a usage example |
| Forgetting `--!strict` in one file | That file silently opts out | `.luaurc` with `languageMode: strict`, plus the comment |

## Exercises

1. **Tagged state for a crate.** A loot crate can be `sealed`, `opening` (with a `finishesAt` time and the `openerId`), `open` (with a list of item definition ids) or `looted`. Write the `CrateState` type and a function `tick(state, now)` that moves `opening` to `open` when the time passes. Use `assertNever` to make it exhaustive.
2. **A `Check.map` combinator.** Write `Check.map(keyChecker, valueChecker, maxCount)` that validates a dictionary such as `{ [string]: number }`. It must reject non-matching keys, more than `maxCount` entries and any failing value, with a path like `prices["sword"]`. Write three tests.
3. **`Check.union`.** Write `Check.union(...)` that accepts a value if any one of the given checkers accepts it, and returns a message listing every failure if none does. Use it to validate a `{ kind: "move", to: Vector } | { kind: "ping" }` style message (use plain tables with `x`, `y`, `z` numbers for the vector so it runs outside Roblox).
4. **A typed event map.** Using `keyof` and `index`, write the type of a function `fire<K>(event: K & keyof<Events>, payload: index<Events, K>)` for an `Events` type with three events, and explain in two sentences what the analyzer catches that a plain `(string, any)` signature would not.
5. **Result pipelines.** Write `Result.all(results)` that returns `ok` with an array of values when every result is ok, or the first error otherwise. Test it with an empty array, all ok, and a failure in the middle.
