# Chapter 3: Luau's type system


Luau's types are optional, checked by Studio as you type, and erased before the code runs. They cost nothing at runtime and catch a whole class of bugs (a misspelt property, a forgotten `nil` check, a string where a number belongs) before you press Play. This chapter teaches enough of the type system to write the rest of the book in strict mode, which is what this book recommends for every module you write.

## 3.1 Gradual typing and the three modes

A comment on the first line of a script sets how hard Studio checks it:

| Mode | First line | What it checks |
| --- | --- | --- |
| No checking | `--!nocheck` | Nothing. |
| Non-strict | `--!nonstrict` | Errors your code would certainly hit at runtime, and lint-style warnings such as unknown globals. Unannotated values are treated loosely. |
| Strict | `--!strict` | Everything. Every value gets a type, inferred or written, and mismatches are errors. |

With no comment, a script uses the place's default, set by `Workspace.LuauTypeCheckMode`; Roblox's templates set it to non-strict.

Since November 2025, Luau's **new type solver** is the default for non-strict and no-check scripts. Strict scripts stay on the older solver unless you opt in by setting `Workspace.UseNewLuauTypeSolver` to `Enabled`. The new solver infers more precisely, supports read-only properties and type functions, and needs fewer casts. Roblox has said the old solver stays available through 2026. For a new project, turn the new solver on and write modules in strict mode: the examples in this book assume both.

Types never change what code does. A script with type errors still runs exactly as it would without annotations. The errors are advice, shown as red underlines in the editor and in the **Script Analysis** window.

## 3.2 Annotations and inference

You annotate with a colon. Return types follow the parameter list:

```lua
--!strict
-- Runs in any Luau
local maxHealth: number = 100
local playerName: string = "Ada"

local function heal(current: number, amount: number): number
	return math.min(current + amount, maxHealth)
end

print(heal(90, 25)) --> 100
```

In practice you annotate function parameters and returns, and let Luau infer locals. `local count = 0` is already a `number`; writing `: number` adds nothing.

The basic types are `nil`, `boolean`, `number`, `string`, `thread`, `buffer`, `vector`, and the Roblox data types such as `Vector3` and `CFrame`. `any` switches checking off for a value. `unknown` accepts anything but makes you check what it is before use, which is exactly right for data from outside (a remote argument, a data store value). `never` is the type of something that cannot exist, such as the result of a function that always errors.

## 3.3 Optional types, unions and refinement

`T?` means "a `T` or `nil`". A union `A | B` means "an `A` or a `B`". Luau refuses to let you use an optional value as if it were definitely there:

```lua
--!strict
-- Runs in any Luau
local function describe(name: string?): string
	-- return "Player " .. name   -- type error: name may be nil
	if name == nil then
		return "Unknown player"
	end
	return "Player " .. name     -- fine: Luau knows name is a string here
end

print(describe(nil), describe("Ada"))
```

That narrowing is called *refinement*. Luau refines on `if x then`, `x ~= nil`, `type(x) == "number"`, `typeof(x) == "Vector3"`, and on Roblox, `instance:IsA("BasePart")`:

```lua
--!strict
-- Studio · refinement with IsA
local function makeGlow(thing: Instance)
	if thing:IsA("BasePart") then
		thing.Material = Enum.Material.Neon -- thing is a BasePart here
	end
end
```

`unknown` values must be refined before use, which forces you to validate:

```lua
--!strict
-- Runs in any Luau
local function readAmount(raw: unknown): number
	if type(raw) == "number" and raw == raw then -- raw == raw rules out NaN
		return raw
	end
	return 0
end
print(readAmount(5), readAmount("5"), readAmount(0 / 0)) --> 5  0  0
```

## 3.4 Table types

Table types describe shapes. Arrays are `{T}`; dictionaries are `{[K]: V}`; records list their fields:

```lua
--!strict
-- Runs in any Luau
type Item = {
	id: string,
	name: string,
	price: number,
	tags: { string },          -- an array of strings
	stock: { [string]: number }, -- a dictionary from shop name to count
}

local sword: Item = {
	id = "sword",
	name = "Iron Sword",
	price = 120,
	tags = { "weapon", "melee" },
	stock = { north = 3, south = 0 },
}
print(sword.tags[1], sword.stock.north)
```

With the new solver you can mark fields `read` (readable but not writable through this type) or `write`. Read-only fields are useful for configuration you hand to other code:

```lua
--!strict
type ShardConfig = {
	read value: number,
	read color: string,
}
```

A table literal you build up field by field is *unsealed* while you build it in one scope: Luau lets you add fields until it leaves that scope, then seals it. A sealed table rejects unknown fields, which is how strict mode catches `player.levle = 5`.

## 3.5 Singleton types and tagged unions

A string or boolean literal can be a type of its own. `"Speed" | "Magnet"` accepts exactly those two strings. That makes *tagged unions* possible: a union of tables told apart by one field. The `Upgrades` module from the running project uses one for its result:

```lua
--!strict
-- Runs in any Luau
type BuyResult = { ok: true, cost: number } | { ok: false, reason: string }

local function explain(result: BuyResult): string
	if result.ok then
		return `bought for {result.cost}` -- Luau knows result has cost here
	else
		return `refused: {result.reason}`  -- and reason here
	end
end

print(explain({ ok = true, cost = 25 }))
print(explain({ ok = false, reason = "needs 40 shards" }))
```

This pattern is better than returning `nil, errorMessage`, because callers cannot forget to check, and the type of each branch is exact.

## 3.6 Function types and generics

Function types use `->`: `(number, number) -> number`. Several returns go in parentheses: `(string) -> (boolean, string?)`. A function that takes a callback says so in its signature:

```lua
--!strict
-- Runs in any Luau
local function retry(attempts: number, action: () -> boolean): boolean
	for _ = 1, attempts do
		if action() then
			return true
		end
	end
	return false
end

local tries = 0
print(retry(3, function()
	tries += 1
	return tries == 2
end), tries) --> true  2
```

*Generics* let one function work for many types while keeping the link between input and output. `<T>` declares a type parameter:

```lua
--!strict
-- Runs in any Luau
local function firstWhere<T>(list: { T }, predicate: (T) -> boolean): T?
	for _, item in list do
		if predicate(item) then
			return item
		end
	end
	return nil
end

local big = firstWhere({ 3, 8, 12 }, function(n) return n > 5 end) -- number?
local ada = firstWhere({ "Linus", "Ada" }, function(s) return s:sub(1, 1) == "A" end) -- string?
print(big, ada) --> 8  Ada
```

`T...` is a generic *type pack*: any number of values of any types. The `Signal` module (Chapter 6) uses it so that a `Signal<Player, number>` passes exactly a player and a number to its handlers.

## 3.7 Type aliases, export and typeof

`type Name = ...` makes an alias, visible in the file that declares it. `export type` makes it visible to any script that requires the module:

```lua
--!strict
-- Runs in any Luau (a ModuleScript)
export type UpgradeId = "Speed" | "Magnet"

local Upgrades = {}
function Upgrades.describe(id: UpgradeId): string
	return if id == "Speed" then "Swift Boots" else "Shard Magnet"
end
return Upgrades
```

Another script then writes:

```lua
--!strict
-- Studio · using an exported type
local Upgrades = require(game:GetService("ReplicatedStorage").Shared.Upgrades)
local choice: Upgrades.UpgradeId = "Speed"
print(Upgrades.describe(choice))
```

`typeof(expression)` in a type position gives the type of a value, which saves writing big types by hand: `type Defaults = typeof(DEFAULTS)`. In a runtime position, `typeof` is the Roblox function that returns a type name string. Context decides which you get.

Luau also has built-in *type functions* such as `keyof<T>` (a union of a table type's keys as singleton strings) and `index<T, K>`. With the new solver you can write your own with `type function`, which runs ordinary Luau code on types at check time:

```lua
--!strict
type Prices = { Speed: number, Magnet: number }
type PriceKey = keyof<Prices> -- "Speed" | "Magnet"

-- A user-defined type function: the same as keyof, written by hand.
type function stringKeys(t)
	local keys = {}
	for key in t:properties() do
		table.insert(keys, key)
	end
	return types.unionof(table.unpack(keys))
end
type AlsoPriceKey = stringKeys<Prices>
```

You will rarely need your own type functions in game code; they shine in libraries. Know that they exist.

## 3.8 Casts and escape hatches

`expression :: Type` tells the checker to treat a value as a type. Use it when you know more than Luau can, most often with the data model:

```lua
--!strict
-- Studio · casting a found child
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local remotes = ReplicatedStorage:WaitForChild("Remotes")
local collect = remotes:WaitForChild("CollectShard") :: RemoteEvent
collect:FireServer() -- a type error without the cast: WaitForChild returns Instance
```

A cast is a promise, not a check. If the object is not really a `RemoteEvent`, the code fails at runtime with no warning beforehand. Prefer refinement (`if x:IsA("RemoteEvent") then`) when the object might legitimately be something else, and casts when anything else would be a bug in your place.

Casting through `any` (`(x :: any) :: Foo`) silences every check. The new solver needs it far less often than the old one; when you reach for it, leave a comment saying why.

## 3.9 Typing classes

Luau has no `class` keyword. Classes are tables with metatables, and the type of an object is easiest to get from the constructor itself:

```lua
--!strict
-- Runs in any Luau
local Counter = {}
Counter.__index = Counter

type CounterData = { count: number, step: number }
export type Counter = setmetatable<CounterData, typeof(Counter)>

function Counter.new(step: number): Counter
	local self = { count = 0, step = step }
	return setmetatable(self, Counter)
end

function Counter.increment(self: Counter): number
	self.count += self.step
	return self.count
end

local c = Counter.new(5)
c:increment()
print(c:increment()) --> 10
```

`setmetatable<A, B>` is a built-in type function in the new solver that describes "table `A` with metatable `B`". Under the old solver, write `type Counter = typeof(setmetatable({} :: CounterData, Counter))` instead. Both describe the same thing: an object whose fields come from `CounterData` and whose methods come from `Counter`.

An alternative that avoids metatables altogether is to return a table of closures, which is what this book's `RateLimiter` and `Signal` modules do. Closures make private state truly private and the types simple; metatables use less memory when you create thousands of objects. Either is fine.

## 3.10 Roblox types

Every Roblox class is a type: `Part`, `Model`, `Player`, `Humanoid`, `RemoteEvent`. Class inheritance carries over, so a `Part` is a `BasePart` is a `PVInstance` is an `Instance`. Properties are typed (`part.Size: Vector3`), events are `RBXScriptSignal`, and methods have full signatures, so autocomplete knows what `player.Character` is (`Model?`, because a player may have no character yet).

The usual friction points, and their fixes:

- `FindFirstChild` returns `Instance?`. Check for `nil` and refine with `IsA`, or cast if absence is impossible.
- `WaitForChild` returns `Instance`. Cast to the class you expect.
- `player.Character` is optional. Read it once into a local and check it.
- Children you made in Studio are not known to the type checker by name (`workspace.Arena.Floor` is typed loosely). The cast-on-lookup pattern from section 3.8, done once at the top of a script, keeps the rest of the script precise.

## 3.11 Checking types outside Studio

Studio's checker covers scripts inside a place. Projects kept as files (Chapter 19) use `luau-lsp`, an editor extension that brings the same checking, with Roblox's API definitions, to Visual Studio Code. The standalone `luau-analyze` program from the Luau release checks plain `.luau` files from the command line and suits continuous integration for pure modules.

## 3.12 Reading type errors

Type errors can look intimidating. Most say one of a few things:

| Error text (shortened) | Meaning | Usual fix |
| --- | --- | --- |
| `Type 'nil' could not be converted into 'number'` | A value that may be `nil` is used where a definite value is required | Check for `nil` first, or give a default with `or` |
| `Key 'levle' not found in table 'Profile'` | A misspelt or missing field on a sealed table | Fix the spelling, or add the field to the type |
| `Type 'string' could not be converted into 'number'` | Wrong kind of value | Convert (`tonumber`), or fix the source |
| `Cannot call a value of type 'Instance?'` / `Unknown global` | You used something that may not exist, or a name that is not defined | Refine or cast; check the spelling and the `local` |
| `Not all codepaths in this function return 'number'` | Some branch falls off the end without returning | Add the missing `return` |
| `TypeError: Type pack '...' could not be converted` | Wrong number of arguments or return values | Count them against the signature |

When an error points at a line far from the real mistake, the cause is often an *inferred* type: Luau inferred a narrower type from an earlier assignment than you intended. Add an annotation where the variable is declared, and the error moves to the line that is really wrong.

## 3.13 Typing the data model

Instances you build in Studio are not known to the checker by name, so `workspace.Arena.Floor` is typed loosely. Three techniques keep scripts precise:

**Look up once, cast once.** Gather the instances a script needs at the top, each with a cast, and use typed locals after that:

```lua
--!strict
-- Studio · typed references at the top of a script
local arena = workspace:WaitForChild("Arena") :: Model
local floor = arena:WaitForChild("Floor") :: BasePart
local shopPrompt = arena:WaitForChild("ShopStand"):WaitForChild("ShopPrompt") :: ProximityPrompt
```

**A checked lookup helper.** When the wrong class would be a real possibility, check instead of casting. With a generic and the class name, the helper both checks at runtime and returns a typed value:

```lua
--!strict
-- Studio · ReplicatedStorage/Shared/Find
local Find = {}

-- Waits for a child and checks its class; errors with a clear message if it is wrong.
function Find.child<T>(parent: Instance, name: string, className: string): T
	local child = parent:WaitForChild(name, 10)
	if child == nil then
		error(`{parent:GetFullName()}.{name} did not appear`, 2)
	end
	if not child:IsA(className) then
		error(`{child:GetFullName()} is a {child.ClassName}, expected {className}`, 2)
	end
	return child :: any
end

return Find
```

Used as `local floor: BasePart = Find.child(arena, "Floor", "BasePart")`, a renamed or replaced part fails loudly at startup with a message naming the problem, instead of failing obscurely later.

**Types for attribute bags.** Attributes return `any`. Read them through small typed accessors (`local function shardValue(shard: Model): number`) that validate once, as Shard Rush does for `Value`.

## 3.14 How much to type

Strict typing everywhere is the goal for modules, but be pragmatic:

- **Type the boundaries first**: module APIs (exported functions and types), remote handlers (as `unknown`), data loaded from stores. That is where wrong values enter.
- **Let inference do the inside.** Locals inside functions rarely need annotations.
- **Use `any` deliberately and visibly**, with a comment, when the type system cannot express something (some metatable tricks, highly dynamic data). An honest `any` beats a misleading type.
- **Do not fight the checker with casts.** If you need many casts in one function, the design is usually fighting the types: restructure the data instead.

## Exercises

1. Add types to this function and make it pass strict mode: `local function average(list) local total = 0 for _, n in list do total += n end return total / #list end`. What should it return for an empty list, and how will you express that in its type?
2. Define a tagged union `RoundState` with three states: `{ phase: "waiting", playersNeeded: number }`, `{ phase: "playing", endsAt: number }` and `{ phase: "ended", winner: string? }`. Write `describe(state: RoundState): string` that handles each.
3. Write a generic function `map<A, B>(list: {A}, f: (A) -> B): {B}` and use it to turn `{1, 2, 3}` into `{"1", "2", "3"}`.
4. Explain the difference between `x :: Part` and `if x:IsA("Part") then`. Give one situation where each is the right choice.
5. A teammate declares `local data: any = DataStore:GetAsync(key)`. Explain what checking they have lost, and rewrite the declaration with a better type.
6. This function has a type error under strict mode. Find it, explain it, and fix it: `local function shardValue(shard: Model): number local v = shard:GetAttribute("Value") return v end`.
7. Write a `Result<T>` tagged union type (`{ ok: true, value: T } | { ok: false, error: string }`) and a generic function `tryParseNumber(s: string): Result<number>`. Show a caller that handles both cases without casts.
