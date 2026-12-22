# Chapter 7: Debugging, errors and logging


Every game has bugs; good developers find them quickly. This chapter covers reading Roblox error messages, Studio's debugger, how to test multiplayer behaviour, a strategy for handling errors (which to catch, which to let crash), retrying failed network calls, and logging that still helps when the bug happens in a live server you cannot attach a debugger to.

## 7.1 Reading an error

When a script errors, the Output shows the message in red, followed by a stack trace: the script and line where it happened, and the chain of calls that led there. Click a line to jump to it. Read the *first* line of your own code in the trace; lines inside Roblox's code rarely help.

Most Roblox errors are one of a dozen kinds. Learn to recognise them:

| Message | Usual cause | Usual fix |
| --- | --- | --- |
| `attempt to index nil with 'Humanoid'` | Something before `.Humanoid` was `nil`: often `player.Character` between lives | Check for `nil`, or wait for it |
| `X is not a valid member of Y` | A child that is not there (yet), or a typo in its name | `WaitForChild`, or check the name |
| `attempt to call a nil value (method 'Fire')` | A method name typo, or a dot instead of a colon, or a missing `__index` | Check the name and the colon |
| `attempt to perform arithmetic (add) on nil and number` | A variable you expected to hold a number is `nil` | Find where it should have been set |
| `Infinite yield possible on 'ReplicatedStorage:WaitForChild("Remotes")'` | A warning: the child has not appeared after 5 seconds | A typo, a server script that never created it, or streaming |
| `Unable to assign property X. Y expected, got Z` | Wrong type for a property, such as a number for a `Vector3` | Convert, or fix the value |
| `Script timeout: exhausted allowed execution time` | A loop that never yields | Add `task.wait()` or fix the loop condition |
| `Maximum event re-entrancy depth exceeded` | Events firing each other in a cycle | Break the cycle (Chapter 5's deferred events) |
| `DataStore request was added to queue` | Too many data store calls | Save less often (Chapter 15) |
| `Requested module experienced an error while loading` | The required module errored at its top level | Look further up the Output for the real error |

The last row deserves emphasis: when a module fails to load, the error you see first is about the `require`, and the cause is an earlier line in the Output. Scroll up.

## 7.2 The Studio debugger

`print` debugging works, but the debugger is faster for anything non-trivial:

1. **Set a breakpoint** by clicking in the margin left of a line number. A red dot appears.
2. **Run** the game with Play. When execution reaches the line, the game pauses and the line is highlighted.
3. **Inspect.** The **Watch** window evaluates expressions you add; the **Call Stack** shows how you got here and lets you inspect variables in each caller; hovering over a variable shows its value.
4. **Step.** *Step Into* (F11) enters the function called on this line, *Step Over* (F10) runs it and stops on the next line, *Step Out* (Shift+F11) runs to the end of the current function. *Resume* (F5) continues to the next breakpoint.

Right-click a breakpoint to make it **conditional** (pause only when an expression is true, such as `player.Name == "Builderman"` or `amount > 1000`) or turn it into a **logpoint**, which prints a message without pausing and without editing your code. Logpoints are ideal for code that runs every frame, where a pause would be useless.

Breakpoints work on both server and client scripts. In a Start test with several players, each client window has its own debugger state; set breakpoints in the window you are watching.

## 7.3 Debugging multiplayer and the network

Many Roblox bugs only appear with more than one player or with real latency:

- **Test with several players** using **Start** with a player count of two or more. Bugs where one player's state leaks to another (a shared table not keyed by player) show up immediately.
- **Add artificial lag.** Studio's settings include network options (search the settings for "replication lag") that delay replication in tests, so you see what a player on a slow phone network sees: shards that vanish late, a shop that answers slowly, double-clicks that send two requests.
- **Switch the Explorer between client and server** (Chapter 1) to see whether an object exists on each side.
- **Watch the remotes.** A temporary logpoint in each `OnServerEvent` handler shows exactly what clients send, in what order.

## 7.4 Errors are values: error, pcall and xpcall

`error(message, level)` raises an error. The `level` says whose fault it is: level 1 (the default) blames the line that called `error`; level 2 blames the caller of the current function, which is right for argument checks:

```lua
--!strict
-- Runs in any Luau
local function setVolume(v: number)
	if v < 0 or v > 1 then
		error(`volume must be between 0 and 1, got {v}`, 2) -- blame the caller
	end
end

local ok, err = pcall(setVolume, 5)
print(ok, err) --> false  ...: volume must be between 0 and 1, got 5
```

`pcall(f, ...)` calls `f` and catches any error, returning `false` and the error instead of crashing. `xpcall(f, handler, ...)` also calls `handler` with the error *while the stack still exists*, so the handler can capture a traceback, which `pcall` loses:

```lua
--!strict
-- Runs in any Luau
local function risky()
	local t: any = nil
	return t.field -- errors
end

local ok, trace = xpcall(risky, function(err)
	return debug.traceback(tostring(err), 2)
end)
print(ok)
print(trace) -- the message plus the stack at the moment of the error
```

Errors need not be strings. `error({ code = "NOT_FOUND", item = "sword" })` raises a table, which a `pcall` caller can inspect. Use this sparingly; most game code is clearer with return values (the tagged unions of Chapter 3) for expected failures.

## 7.5 What to catch, and what to let crash

The most important decision is *which* errors to handle:

- **Expected failures: handle them.** Network calls (data stores, `UserOwnsGamePassAsync`, `TeleportAsync`, `HttpService`, `FilterStringAsync`) fail in normal operation. Wrap them in `pcall`, decide what the game should do when they fail, and retry where it makes sense.
- **Bad input from clients: handle it**, by validation that returns early (Chapter 9), not by catching errors.
- **Bugs in your own code: do not hide them.** A `pcall` around a whole system turns a crash you would notice into silent wrong behaviour. Let programmer errors surface in the Output, where you will see and fix them.
- **Isolate independent systems.** One exception: at the *boundaries* between independent systems (each service's `start`, each round, each component), a `pcall` with a loud `warn` keeps one bug from taking down everything else. Chapter 6's entry scripts and Chapter 21's round loop do this. The error is still logged; it just does not spread.

A rule of thumb: every `pcall` should be followed by code that either handles the failure meaningfully or logs it loudly. A `pcall` whose result is ignored is a bug hider.

## 7.6 Retrying with backoff

When a network call fails, trying again immediately often fails too, and hammering a busy service makes things worse. *Exponential backoff* waits longer after each failure: 1 second, then 2, 4, 8, up to a cap. The tested `Retry` module implements it with an injected `wait`, so tests run instantly:

```lua
--!strict
-- Retry: call a function that may fail, retrying with exponential backoff.
-- `wait` is injected: on Roblox pass task.wait; in tests pass a fake.

export type Options = {
	attempts: number,      -- total tries, at least 1
	baseDelay: number,     -- seconds before the second try
	maxDelay: number,      -- cap on any single delay
	wait: (number) -> (),
	onRetry: ((attempt: number, err: any) -> ())?,
}

local Retry = {}

-- Returns true and the function's result, or false and the last error.
function Retry.call<T>(fn: () -> T, options: Options): (boolean, T | any)
	local lastErr: any = nil
	for attempt = 1, options.attempts do
		local ok, result = pcall(fn)
		if ok then
			return true, result
		end
		lastErr = result
		if attempt < options.attempts then
			if options.onRetry then
				options.onRetry(attempt, result)
			end
			local delay = math.min(options.baseDelay * 2 ^ (attempt - 1), options.maxDelay)
			options.wait(delay)
		end
	end
	return false, lastErr
end

return Retry
```

On Roblox, pass `task.wait`:

```lua
--!strict
-- Studio · retrying a pass ownership check
local MarketplaceService = game:GetService("MarketplaceService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Retry = require(ReplicatedStorage.Shared.Retry)

local function ownsPass(userId: number, passId: number): boolean
	local ok, owns = Retry.call(function()
		return MarketplaceService:UserOwnsGamePassAsync(userId, passId)
	end, {
		attempts = 3,
		baseDelay = 1,
		maxDelay = 4,
		wait = task.wait,
		onRetry = function(attempt, err)
			warn(`pass check attempt {attempt} failed: {err}`)
		end,
	})
	return ok and owns == true -- deny on failure (Chapter 17)
end
```

Do not retry everything. Retrying a refused purchase, a validation failure or a bug just repeats the failure. Retry only operations that fail for temporary reasons, and cap the total time so a player is not left waiting forever.

## 7.7 Logging

`print` writes to the Output; `warn` writes in orange and is easier to spot. In a live server, both go to the Developer Console's server log, which you (the owner) can open in any live server you join. That log is short and disappears with the server, so think about what to log:

- **Log decisions and failures, not every frame.** "Load attempt 3 for 12345 failed: 502" helps; "frame 18234" does not.
- **Include identifiers.** The `UserId`, the product id, the round number. A log line without context is a puzzle.
- **Use levels** so you can turn detail down in production.

A small logger keeps the habit consistent:

```lua
--!strict
-- Studio · ReplicatedStorage/Shared/Log
local RunService = game:GetService("RunService")

export type Level = "debug" | "info" | "warn" | "error"
local ORDER: { [Level]: number } = { debug = 1, info = 2, warn = 3, error = 4 }

local Log = {}
Log.minimum = if RunService:IsStudio() then "debug" else "info" :: Level

local function emit(level: Level, tag: string, message: string)
	if ORDER[level] < ORDER[Log.minimum] then
		return
	end
	local side = if RunService:IsServer() then "S" else "C"
	local line = `[{side}][{level}][{tag}] {message}`
	if level == "warn" or level == "error" then
		warn(line)
	else
		print(line)
	end
end

function Log.for_(tag: string)
	return {
		debug = function(message: string) emit("debug", tag, message) end,
		info = function(message: string) emit("info", tag, message) end,
		warn = function(message: string) emit("warn", tag, message) end,
		error = function(message: string) emit("error", tag, message) end,
	}
end

return Log
```

Each module creates its own tagged logger: `local log = Log.for_("PlayerData")`, then `log.warn(`load failed for \{player.UserId\}`)`. (`for` is a keyword, hence `for_`.)

To collect errors from every script in one place, connect `ScriptContext.Error`, which fires with the message, stack trace and script whenever any script errors on that side:

```lua
--!strict
-- Studio · ServerScriptService/ErrorCounter
local ScriptContext = game:GetService("ScriptContext")

local counts: { [string]: number } = {}

ScriptContext.Error:Connect(function(message: string, trace: string, script: Instance?)
	local key = `{if script then script:GetFullName() else "?"}: {message}`
	counts[key] = (counts[key] or 0) + 1
	if counts[key] == 1 or counts[key] % 100 == 0 then -- first time, then every 100th
		warn(`[ErrorCounter] x{counts[key]} {key}`)
	end
end)
```

The Creator Hub's analytics also collect errors from live servers and clients, grouped by message, so you can see which errors players are hitting most after an update. Check it after every release.

Never log secrets, and be careful with personal data: a log of chat text or a player's purchase history does not belong in a third-party logging service.

## 7.8 A debugging method

When a bug resists, slow down and work systematically:

1. **Reproduce it.** Find the exact steps. A bug you can trigger on demand is half fixed. If it only happens in live servers, add logging around the suspected code and wait for it.
2. **Isolate it.** Cut the problem in half: is the bad value already wrong when it arrives from the client, or does the server make it wrong? Logpoints at each step narrow it fast.
3. **Explain it.** State the cause in a sentence before you change code. "The shop sells two levels because the handler yields between the check and the deduction" is a cause; "the shop is broken" is not.
4. **Fix it, then prove it.** If the cause lives in a pure module, add a test that fails before the fix and passes after. That test stops the bug returning.

## 7.9 Shard Rush: retries and logs

Apply the chapter to the game:

- `PlayerDataService.onPlayerAdded` (Chapter 15) already backs off between load attempts; it could use `Retry.call` with `attempts = 6`, `baseDelay = 2` and `maxDelay = 15`, which is exactly its current schedule.
- `MonetizationService.refreshPass` gains a retry for transient failures, as in section 7.6.
- Every service creates a tagged logger, and logs loads, saves, purchases and refused requests with the player's `UserId`.
- An `ErrorCounter` script runs on the server, and a client version reports a count of client errors to the server at most once a minute (Exercise 4), so you notice client bugs players never report.

## Exercises

1. A script errors with `attempt to index nil with 'leaderstats'` on the line `player.leaderstats.Shards.Value += 1`, but only sometimes. Give two possible causes and fix the code.
2. Write `safeCall(f, ...)` that behaves like `pcall` but, on failure, returns `false` and a string containing the error *and* a traceback. Use `xpcall`.
3. Using the `Retry` module and a fake `wait`, write a test showing that a function which always fails is called exactly `attempts` times and that the total of the waits is `1 + 2 + 4` for `attempts = 4`, `baseDelay = 1`, `maxDelay = 10`.
4. Write a client controller that counts client script errors with `ScriptContext.Error` and sends the count to the server at most once every 60 seconds through a rate-limited `RemoteEvent`. What must the server check?
5. You find `pcall(function() ShopService.handleBuy(player, id) end)` with its result ignored. Explain what this hides and rewrite it.
