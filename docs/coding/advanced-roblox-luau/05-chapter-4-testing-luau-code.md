# Chapter 4: Testing Luau code


Tests are what let a team change a large game without fear. Without them, every refactor of the trade system is a gamble with players' items, and every fix risks breaking something three systems away that nobody thinks to try in Studio. Chapter 19 of the first book wrote a handful of tests for Shard Rush's rules. This chapter builds the testing practice Rift Raiders runs on: a test framework small enough to read in five minutes, fakes for the engine, property-based tests that search for bugs you did not think of, and a way to run engine tests inside real Roblox servers from CI.

## 4.1 What to test, and how much

Not all code deserves the same testing. A useful map:

| Code | How to test | Where it runs | How much |
| --- | --- | --- | --- |
| Shared core: rules, validators, economy, encoders | Unit tests and property tests | Any Luau, in CI on every pull request | Nearly all of it |
| Services, with engine access behind adapters | Unit tests with fakes for the adapters | Any Luau, in CI | The decision logic; not the wiring |
| Adapters | A few integration tests against the real API | Inside Roblox, on the test experience | Happy path and one failure each |
| Whole game | Smoke tests and playtests | Test place, before release | The critical paths: join, play a run, extract, trade, buy |

The shape matters more than the numbers: many fast tests at the bottom, a few slow ones at the top. A test that runs in a millisecond gets run hundreds of times a day. A test that needs a live server runs before a release, if someone remembers.

Rift Raiders' rule from Chapter 2, that the shared core never touches the engine, is what makes this possible. Code that decides is pure and tested exhaustively; code that acts on the engine is thin and tested lightly.

## 4.2 A test framework you can read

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

## 4.3 Writing good unit tests

A good test is fast, deterministic and readable, and fails for one reason. Habits that get there:

- **One behaviour per test, named as a sentence.** "rejects a trade when the partner left" tells you what broke when it fails. "test trade 3" does not.
- **Arrange, act, assert.** Build the inputs, call the function once, check the result. If a test needs two acts, it is two tests.
- **Test behaviour, not implementation.** Check what `TradeRules.validate` returns, not which helper it called. Tests tied to internals break on every refactor and teach the team to delete tests.
- **No randomness, no real time.** Seeded random generators and fake clocks only. A test that fails one run in fifty is worse than no test, because it teaches people to ignore red builds.
- **Test the edges.** Zero, one, the maximum, one past the maximum, negative, `NaN`, empty tables, duplicate entries. Most bugs live at edges.

## 4.4 Fakes for the engine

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

## 4.5 Property-based testing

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

### Walkthrough: a property test finds a real bug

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

A unit test for the buggy version might check "adding 3 to stacks \{4\} gives \{7\}" and pass. The bug only appears when more items arrive than fit in one new stack. The property says what must always be true:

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

## 4.6 Golden tests for generated content

Procedural generation (Chapter 14) produces large outputs, such as a whole rift layout from a seed. Writing expectations by hand is impractical, but you still want to know when the output changes. A **golden test** saves the output for a few fixed seeds to a file the first time, and later compares against it. When the generator changes on purpose, a person reviews the difference and updates the files. When it changes by accident (someone reordered two random draws), the test catches it.

Golden tests are why `Rng` must be stable: the same seed must give the same layout in a year's time, or saved "daily rift" seeds would generate different maps for players who share them.

## 4.7 Testing services with fakes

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

## 4.8 Tests inside Roblox

Some code can only be tested inside the engine: adapters, physics queries, instance cleanup. Two frameworks are widely used:

- **Jest-Lua** is a Luau port of JavaScript's Jest, maintained by the jsdotlua project and used by Roblox itself. Install it with Wally as dev dependencies (`jsdotlua/jest` and `jsdotlua/jest-globals`), write `*.spec` modules using `it` and `expect` from `JestGlobals`, and start the run with `runCLI` from a script. It needs the `debug.loadmodule` API, which its documentation explains how to enable for Studio.
- **TestEZ**, Roblox's older framework, is still found in many codebases. New projects should prefer Jest-Lua.

Inside Studio, run engine tests from a plugin or a Script in `ServerStorage/Tests` that you enable only in a test place. Never leave test runners in the shipped place.

## 4.9 Running Roblox tests from CI with Open Cloud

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

## 4.10 Multiplayer and load testing

Networking bugs appear only with several players. Studio's **Test** tab can start a local server with several clients (**Clients and Servers**), which is enough to test trades, squads and replication by hand. For latency, Studio's network simulation settings add delay and packet loss to test clients, which is how you check the prediction code in Chapter 8 under realistic conditions.

Load testing a full server (does a 40-player server hold 60 frames per second during a rift collapse?) has no complete local substitute. Rift Raiders does three things:

1. **Bots on the server.** A test-only service spawns fake players as NPC characters driven by the same input code paths as real players, to stress the server's simulation and networking.
2. **Soak tests on the test experience.** The team plays the test place together for an hour before a major release, with the MicroProfiler and memory stats recorded (Chapter 11).
3. **Gradual rollout.** New server code is published to the live place on a quiet day, and the team watches crash rates and server frame times before the weekend.

## 4.11 Keeping tests healthy

- **A red build stops the line.** If `main` fails CI, fixing it comes before any new work.
- **Fix or delete flaky tests the day they flake.** A flaky test is a bug in either the test or the code; both are worth knowing.
- **Tests are reviewed like code.** A pull request that adds a feature without tests, or changes a test to make it pass, gets a question in review.
- **Speed is a feature.** The 119 unit tests in this book's chapters run in under four seconds together; the slow ones are a handful of simulations (the economy, A/B statistics and the whole-rift test in Chapter 17), which take most of the full suite's 45 seconds. Keep the fast tests fast and tag the slow ones, so developers run the fast set on every save and CI runs everything. If the suite gets slow, people stop running it locally.

## 4.12 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Using `math.random` or `Random.new()` unseeded in tests | Tests pass or fail at random | Seeded `Rng` everywhere in tests |
| Tests that read the real clock | Fail at midnight, on month boundaries, in other time zones | Inject a clock; use a fake |
| Mocks that assert on every call | Refactors break tests even when behaviour is correct | Fakes, and assertions on outcomes |
| Engine tests against the live experience | Test code writes to real players' data | A separate test experience |
| Test runner left in the shipped place | Players can trigger test code; extra attack surface | Tests in `ServerStorage`, test runners only in test builds |
| Only happy-path tests | Edge-case bugs ship | Property tests and explicit edge cases |
| One test checking five behaviours | A failure does not say what broke | One behaviour per test, named as a sentence |

## Exercises

1. **`toContain`.** Add an `expect(list).toContain(value)` matcher to `Spec` that passes if any element of the array is `toEqual` to `value`, with a clear failure message. Write two tests for it.
2. **A generator for strings.** Write `Gen.string(alphabet, maxLength)` with shrinking (shorter strings first, then earlier alphabet letters). Use it to check the property that `Check.string(20)` accepts exactly the strings of length 20 or less made of ASCII letters.
3. **Round-trip property.** Write a property test for a pair of functions `encodeList(list) -> string` and `decodeList(s) -> list` that join integers with commas and read them back. Use it to find the bug in a decoder that reads the numbers with `string.gmatch(s, "%d+")`, and report the counterexample it shrinks to.
4. **Shrinking towards a range.** `Gen.int(5, 50)` shrinks towards 5, not 0. Explain why, using the code, and write a test showing that a property "n < 20" on `Gen.int(5, 50)` shrinks to exactly 20.
5. **Fake clock in a cooldown.** Using the `Cooldown` class from Section 1.7 and a fake clock, write tests that a 2-second cooldown is ready at 0, not ready at 1.99, and ready again at exactly 2.
