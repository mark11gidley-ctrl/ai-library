# Appendix A: Exercise solutions


Every exercise in the book has a worked solution here. Solutions marked as tested were run with the test framework from Chapter 4 on Luau 0.663; engine code is marked "Studio" and was not run.

## Chapter 1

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

## Chapter 2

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

## Chapter 3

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

## Chapter 4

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

## Chapter 5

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

## Chapter 6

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

## Chapter 7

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

## Chapter 8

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

## Chapter 9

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

## Chapter 10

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

## Chapter 11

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

## Chapter 12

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

## Chapter 13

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

## Chapter 14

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

## Chapter 15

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

## Chapter 16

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

## Chapter 17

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
