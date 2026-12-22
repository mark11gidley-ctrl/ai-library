# Chapter 2: Luau for Lua programmers


Luau is Lua 5.1 with a gradual type system, a faster virtual machine and a set of small, sensible additions. If you know Lua, you can read Luau today; this chapter shows what is new, what is missing and the habits that differ on Roblox. Every listing in this chapter runs in plain Luau, outside Roblox, and was run while writing it.

## 2.1 Where Luau came from

Roblox used stock Lua 5.1 until 2019, then replaced it with its own implementation, Luau. Roblox open-sourced Luau in 2021 under the MIT licence, and it is now used outside Roblox too (in some other game studios' tools, in the Lune runtime, and in editors through `luau-lsp`). Luau keeps Lua 5.1's semantics so old code keeps working, borrows a few features from later Lua versions, and adds its own. Its sandbox removes everything a game script should not touch.

## 2.2 A two-minute Lua refresher

If the Lua book is fresh, skip this. Otherwise, the essentials:

```lua
-- Runs in any Luau
local name = "Ada"            -- locals are scoped to their block; always use local
local count = 3               -- one number type: 64-bit floating point
local ready = true            -- booleans; only nil and false are falsy (0 and "" are truthy)

local scores = { 10, 20, 30 } -- arrays are tables with keys 1, 2, 3...
local player = { name = "Ada", level = 4 } -- records are tables with string keys
print(#scores, player.name, player["level"])

local function greet(who: string, times: number?)
	for i = 1, times or 1 do
		print("Hello, " .. who .. " #" .. i) -- .. joins strings
	end
end
greet(name, count)

for key, value in pairs(player) do  -- pairs: every key; ipairs: 1..n in order
	print(key, value)
end

local ok, err = pcall(function()    -- pcall catches errors instead of crashing
	error("something broke")
end)
print(ok, err)
```

Methods are functions stored in tables and called with a colon, which passes the table as `self`. Metatables let tables override operators and lookups; `__index` is how classes are usually built. Closures capture local variables. Coroutines are cooperative threads; on Roblox you rarely create them yourself, because the `task` library (section 2.9) does it for you.

## 2.3 What Luau adds

**Compound assignment.** `+=`, `-=`, `*=`, `/=`, `//=`, `%=`, `^=` and `..=`. They are statements, not expressions, so `a = (b += 1)` is an error.

```lua
-- Runs in any Luau
local shards = 10
shards += 5
shards //= 2      -- floor division: 7
local log = "picked"
log ..= " up"
print(shards, log) --> 7  picked up
```

**`continue`.** Skips to the next loop iteration. It must be the last statement in its block.

```lua
-- Runs in any Luau
for i = 1, 6 do
	if i % 2 == 0 then
		continue
	end
	print(i) --> 1, 3, 5
end
```

**If-then-else expressions.** Lua's `a and b or c` idiom breaks when `b` is `false` or `nil`. Luau has a real conditional expression; `else` is required and there is no `end`:

```lua
-- Runs in any Luau
local level = 7
local rank = if level >= 10 then "gold" elseif level >= 5 then "silver" else "bronze"
local muted = false
local label = if muted then false else "on"  -- the and/or idiom would get this wrong
print(rank, label) --> silver  on
```

**String interpolation.** Backtick strings evaluate expressions inside braces and call `tostring` on the result. Use `\{` for a literal brace.

```lua
-- Runs in any Luau
local who, n = "Ada", 3
print(`{who} has {n} shard{if n == 1 then "" else "s"}`) --> Ada has 3 shards
print(`total: {n * 25}`)                                  --> total: 75
```

When passing an interpolated string straight to a function, use parentheses: `print(`hi`)` works, but `f `x`` (Lua's call-without-parentheses style) does not.

**Generalized iteration.** You can loop over a table directly. It visits `1..#t` in order first, then the other keys in an unspecified order, so it replaces both `ipairs` and `pairs` in most code. A table can define `__iter` to control iteration.

```lua
-- Runs in any Luau
local inventory = { "sword", "shield", gold = 50 }
for key, value in inventory do
	print(key, value) -- 1 sword, 2 shield, then gold 50
end
```

**Floor division `//`.** `7 // 2` is `3`, the same as `math.floor(7 / 2)`. It also works on vectors, flooring each component.

**Number literals.** Binary (`0b1010`) and underscores as separators (`1_000_000`). There is still one number type, a 64-bit double, so integers are exact only up to 2^53.

**String escapes.** `\u{1F48E}` inserts a UTF-8 character, `\x41` a byte, and `\z` skips the line break and indentation that follow it.

**Type annotations.** `local hp: number = 100`, `function f(x: string): boolean`. Chapter 3 is about types.

**Attributes.** `@native` before a function asks the engine to compile it to machine code (section 2.10); `@deprecated` marks a function for the type checker to warn about.

**`const`.** The newest Luau releases add `const` as an alternative to `local` for bindings that can never be reassigned. It is not in every Luau toolchain yet (the Luau 0.663 used to check this book rejects it), so this book uses `local` throughout and `table.freeze` (below) where immutability matters.

## 2.4 Library additions

Luau extends the standard library with functions you would otherwise write yourself:

| Function | What it does |
| --- | --- |
| `table.find(t, v)` | Index of the first `v` in array `t`, or `nil` |
| `table.clear(t)` | Removes every key but keeps the table (and its memory) |
| `table.clone(t)` | Shallow copy, keeping the metatable |
| `table.create(n, v)` | Array of `n` copies of `v`, preallocated |
| `table.freeze(t)`, `table.isfrozen(t)` | Make a table read-only (shallowly) |
| `table.move` | Copy a range between arrays (from Lua 5.3) |
| `string.split(s, sep)` | Split into an array of substrings |
| `math.clamp(x, lo, hi)`, `math.sign(x)`, `math.round(x)` | Common maths helpers |
| `math.noise(x, y, z)` | Perlin noise, handy for terrain and wobble |
| `buffer` library | Fixed-size byte buffers for compact data |
| `utf8` library | UTF-8 helpers (from Lua 5.3) |
| `bit32` library | Bitwise operations |

```lua
-- Runs in any Luau
local names = string.split("Ada,Grace,Linus", ",")
print(#names, table.find(names, "Grace")) --> 3  2

local config = table.freeze({ maxPlayers = 12 })
local ok = pcall(function()
	(config :: any).maxPlayers = 99
end)
print(ok) --> false: frozen tables refuse writes

print(math.clamp(150, 0, 100), math.round(2.5), math.sign(-4)) --> 100  3  -1
```

`table.freeze` is shallow: a frozen table's nested tables are still writable unless you freeze them too, as the `Upgrades` module in Chapter 17 does.

## 2.5 What Luau removes

The sandbox takes away anything that would let a game script escape or misbehave:

- No `io` library and only part of `os`: `os.time`, `os.clock`, `os.date` and `os.difftime` remain. No files, no shell.
- No `loadstring` by default, and no `load` with source text. On Roblox, `ServerScriptService.LoadStringEnabled` can turn `loadstring` on for servers, but leave it off: running strings as code is how many exploits start.
- No `goto` (Lua 5.2+), no integer subtype (Lua 5.3+) and no `<const>`/`<close>` attributes (Lua 5.4). Integer division works on doubles.
- `getfenv` and `setfenv` exist for compatibility, but using them switches off optimisations for the whole script. Never use them.
- `string.dump` and the `debug` library's dangerous parts are gone; `debug.traceback` and `debug.info` remain.

If you learnt Lua 5.4 first, the main adjustments are: no `goto`, no integer subtype, and `//` is always floor division on doubles.

## 2.6 Roblox's extra globals

Inside Roblox, scripts see more globals than plain Luau:

- `game`, `workspace` and `script`: the data model root, the Workspace service and the running script object.
- **Data types** written in C++ and exposed to Luau: `Vector3`, `Vector2`, `CFrame`, `Color3`, `UDim2`, `BrickColor`, `Ray`, `Random`, `TweenInfo`, `DateTime`, `NumberRange` and others. They are *userdata* with methods and operators: `Vector3.new(1, 2, 3) + Vector3.yAxis` works, and so does `v.Magnitude`.
- `Instance.new(className)` creates engine objects (Chapter 5).
- `Enum` holds every enumeration: `Enum.Material.Neon`, `Enum.KeyCode.E`.
- `typeof(x)` is Roblox-aware: it returns `"Vector3"` or `"Instance"` where `type` would say `"userdata"`. Use `typeof` on Roblox.
- `task`, the scheduling library (section 2.9).
- `tick()` and `wait()` still exist but are deprecated. Use `os.clock()` or `time()` and `task.wait()`.

## 2.7 Strings, numbers and their traps

Strings are immutable byte arrays. `#s` counts bytes, not characters, so `#"héllo"` is 6; use `utf8.len` to count characters. Build long strings with `table.concat` on an array of pieces rather than `..` in a loop, which copies the string each time.

Numbers are doubles. `0.1 + 0.2 ~= 0.3`, so compare floats with a tolerance. Integers up to 2^53 (about 9 × 10^15) are exact, which is plenty for currencies, but a counter that adds `0.1` repeatedly will drift; store whole units (cents, not dollars).

Division by zero gives `inf` or `nan`, not an error. `nan ~= nan` is true, which makes `x == x` a NaN test. A client can send you `nan` through a remote; Chapter 9 shows why that matters.

## 2.8 Tables, identity and copying

Tables are passed by reference. `local b = a` does not copy; both names point to one table. `table.clone` makes a shallow copy. A deep copy needs a small recursive function:

```lua
-- Runs in any Luau
local function deepCopy<T>(original: T): T
	if type(original) ~= "table" then
		return original
	end
	local copy = {}
	for key, value in original :: any do
		copy[deepCopy(key)] = deepCopy(value)
	end
	return copy :: any
end

local a = { stats = { hp = 10 } }
local b = deepCopy(a)
b.stats.hp = 99
print(a.stats.hp, b.stats.hp) --> 10  99
```

Two Roblox-specific rules about tables are worth learning now. First, when a table crosses the network through a remote (Chapter 8), it is copied, its metatable is dropped, and mixed array-and-dictionary tables lose data. Second, data stores (Chapter 15) save tables as JSON, so only strings, numbers, booleans and tables of them survive; a `Vector3` or an `Instance` inside a saved table is lost or refused.

## 2.9 The task library and yielding

Roblox runs all scripts on one main thread, switching between them when one *yields*, that is, pauses to wait for something. Functions whose names end in `Async`, such as `DataStore:GetAsync`, yield until they finish. So does `task.wait`.

The `task` library schedules work:

| Function | Effect |
| --- | --- |
| `task.wait(seconds?)` | Yields for at least that long (default: one frame); returns the time actually waited |
| `task.spawn(f, ...)` | Runs `f` now, in a new thread; the caller continues when `f` first yields |
| `task.defer(f, ...)` | Runs `f` a little later, at the next resumption point |
| `task.delay(seconds, f, ...)` | Runs `f` after a delay |
| `task.cancel(thread)` | Stops a thread made by the functions above |
| `task.desynchronize()`, `task.synchronize()` | Move between parallel and serial execution (Chapter 18) |

```lua
-- Studio · ServerScriptService/CountdownExample
local function countdown(from: number)
	for n = from, 1, -1 do
		print(n)
		task.wait(1)
	end
	print("Go!")
end

task.spawn(countdown, 3) -- runs alongside the code below
print("This prints straight away, after 3")
```

Two habits follow. Never write a loop that runs forever without yielding: it freezes the whole server, and Roblox stops scripts that run too long without a yield. And remember that any function which yields lets other code run in between, so the world may have changed by the time it returns. A player may have left during your `GetAsync` call; check before you use them.

## 2.10 Performance habits that carry over

Luau is fast, but some habits help:

- **Keep locals local.** Accessing a local is faster than a global or a table field. Cache services and frequently used functions in locals at the top of a script.
- **Avoid creating tables in hot loops.** Every table is garbage to collect later. Reuse tables, or use `table.clear`.
- **Use `--!native` or `@native` for heavy maths.** A comment `--!native` on a script's first line asks Roblox to compile the whole script to machine code; `@native` does it for one function. It helps number-crunching code (procedural generation, custom physics), not code that mostly calls engine APIs. Measure before and after (Chapter 18).
- **Prefer engine functions.** `workspace:GetPartBoundsInRadius` written in C++ beats a Luau loop over every part.

## 2.11 Metatables in depth

Metatables power classes (Chapter 4), but they do more. A metatable is an ordinary table whose special keys, called *metamethods*, change how the table behaves:

| Metamethod | Runs when |
| --- | --- |
| `__index` | Reading a key the table does not have (a table to look in, or a function) |
| `__newindex` | Writing a key the table does not have |
| `__call` | Calling the table like a function |
| `__tostring` | `tostring(t)` or `print(t)` |
| `__eq`, `__lt`, `__le` | `==`, `<`, `<=` between two tables |
| `__add`, `__sub`, `__mul`, `__div`, `__idiv`, `__mod`, `__pow`, `__unm` | Arithmetic |
| `__concat`, `__len` | `..` and `#` |
| `__iter` | Generalized iteration (`for k, v in t`) |

A read-only proxy shows `__index` and `__newindex` working together:

```lua
--!strict
-- Runs in any Luau
local function readOnly<T>(target: T): T
	return setmetatable({}, {
		__index = target,
		__newindex = function(_, key)
			error(`cannot set {tostring(key)}: table is read-only`, 2)
		end,
	}) :: any
end

local settings = readOnly({ maxPlayers = 12 })
print(settings.maxPlayers) --> 12
print(pcall(function() (settings :: any).maxPlayers = 99 end)) --> false  ...read-only
```

(`table.freeze` does the same job more cheaply for plain tables; proxies are useful when you also want to log or validate access.)

Operator metamethods make small value types read naturally:

```lua
--!strict
-- Runs in any Luau
local Money = {}
Money.__index = Money

local function money(cents: number)
	return setmetatable({ cents = cents }, Money)
end

Money.__add = function(a, b) return money(a.cents + b.cents) end
Money.__eq = function(a, b) return a.cents == b.cents end
Money.__lt = function(a, b) return a.cents < b.cents end
Money.__tostring = function(m) return string.format("$%d.%02d", m.cents // 100, m.cents % 100) end

local total = money(1250) + money(399)
print(tostring(total), total == money(1649), money(5) < money(10)) --> $16.49  true  true
```

Use operator overloading sparingly: `a + b` hiding an expensive or surprising operation makes code harder to read. Roblox's own `Vector3` and `CFrame` are the model to follow: small immutable values where the operator means exactly what you expect.

## 2.12 String patterns and formatting

Luau has Lua's *patterns*, a lightweight cousin of regular expressions, used by `string.find`, `string.match`, `string.gmatch` and `string.gsub`:

| Pattern | Matches |
| --- | --- |
| `%d`, `%a`, `%s`, `%w` | A digit, letter, whitespace, alphanumeric |
| `.` | Any character |
| `+`, `*`, `-`, `?` | One or more, zero or more (greedy), zero or more (lazy), optional |
| `^`, `$` | Start and end of the string |
| `[abc]`, `[^abc]` | A set, or anything not in it |
| `( )` | A capture, returned as a result |
| `%` | Escapes a magic character (`%.` is a literal dot) |

```lua
--!strict
-- Runs in any Luau
local command = "/give Ada 250"
local verb, target, amount = string.match(command, "^/(%a+)%s+(%w+)%s+(%d+)$")
print(verb, target, tonumber(amount)) --> give  Ada  250

for word in string.gmatch("shards, gems,  coins", "[^,%s]+") do
	print(word) --> shards, gems, coins
end

local cleaned = string.gsub("  too   many   spaces  ", "%s+", " ")
print(`[{cleaned}]`) --> [ too many spaces ]
```

`string.format` builds strings with precise number formatting: `%d` (integer), `%.2f` (two decimals), `%5d` (padded), `%02d` (zero-padded), `%s` (string), `%q` (quoted). Interpolation (backticks) is clearer for most messages; `string.format` wins when you need padding or a fixed number of decimals, as in a clock (`string.format("%d:%02d", m, s)`).

Patterns work on bytes, not characters, so `.` matches one byte of a multi-byte character. For user text in other languages, use the `utf8` library (`utf8.len`, `utf8.codes`), and never cut user text with `string.sub` at arbitrary byte positions: you can split a character in half and produce invalid text.

## 2.13 Common mistakes

- **Forgetting `local`.** A variable without `local` is global to the script, survives where you did not expect, and is slower. Strict mode flags unknown globals.
- **Using `#` on dictionaries.** `#t` is only meaningful for arrays without holes. Count dictionary entries with a loop.
- **Holes in arrays.** `t[3] = nil` in the middle of an array makes `#t` unreliable and `ipairs` stop early. Use `table.remove`.
- **Comparing floats exactly.** `if speed == 16.1 then` may never be true after arithmetic. Compare with a tolerance.
- **Modifying a table while iterating it.** Assigning to *other* keys during a `for k, v in t` loop is undefined. Collect changes, then apply them.
- **`and`/`or` as a conditional.** `x and false or y` always gives `y`. Use an if-expression.

## Exercises

1. Rewrite this Lua 5.1 code in idiomatic Luau using compound assignment, an if-expression and interpolation: `local msg; if count == 1 then msg = "1 item" else msg = count .. " items" end; total = total + count`.
2. Write a function `wordCount(s: string): {[string]: number}` that uses `string.split` and generalized iteration to count how often each space-separated word appears.
3. `table.freeze` is shallow. Write `deepFreeze(t)` that freezes a table and every table nested inside it, and show that writing to a nested field then fails.
4. Explain why `local half = shardTotal / 2` might produce a value you cannot store as "whole shards", and give two ways to fix it.
5. A teammate writes `while true do checkRound() end` in a server script. What happens, and how should it be written?
6. Write a `Vector2D` value type with `__add`, `__sub`, `__mul` (by a number), `__eq` and `__tostring`, plus a `length()` method. Show `tostring(v(3, 4) * 2)` and `v(3, 4):length()`.
7. Write `parseCommand(text: string): (string?, {string})` that splits a chat command like `/kick Ada griefing` into the verb (without the slash) and an array of arguments, returning `nil` if the text does not start with `/`.
8. Find and explain the bug: `for i = 1, #list do if list[i] == "remove me" then table.remove(list, i) end end`. Fix it two different ways.
