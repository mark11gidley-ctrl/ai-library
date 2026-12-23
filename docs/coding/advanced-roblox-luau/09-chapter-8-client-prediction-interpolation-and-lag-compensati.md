# Chapter 8: Client prediction, interpolation and lag compensation


Chapter 7 showed that Roblox's server authority model predicts and rolls back for you. This chapter opens the box. You will build client prediction with server reconciliation from scratch, run it over a simulated network with latency, jitter and packet loss, measure what breaks and why, and then build the other half of networked movement: showing *other* entities smoothly with an interpolation buffer and a synchronised clock.

There are three reasons to learn this even though the engine can do it. You need it for systems the engine does not predict, such as a custom vehicle, a grappling hook or Rift Raiders' drones replicated through snapshots (Chapter 6). You need it to debug the engine's prediction when something snaps. And the ideas (sequence numbers, replay, interpolation delay) are the same in every networked game ever made.

## 8.1 The problem in one picture

With 100 milliseconds of latency each way, the round trip is 200 milliseconds:

```text
time (ms)    0          100          200
client       press W ----------------------> sees movement (no prediction)
server                  receives W, moves
                        sends new state ----------> arrives at 200
```

Without prediction, every key press takes 200 milliseconds to show, which feels like moving through syrup. With prediction, the client moves immediately and the server's state, when it arrives, should agree with what the client already showed. The work is in handling the times it does not agree.

## 8.2 Determinism and a fixed time step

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

## 8.3 Prediction and reconciliation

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

## 8.4 An experiment over a bad network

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

## 8.5 Hiding corrections

A correction of a few centimetres can be applied instantly. A larger one looks like a teleport. Two techniques make corrections gentle:

- **Smooth the visual, not the state.** Keep the corrected state as the truth for simulation, but draw the character at an offset that decays to zero over 100 to 200 milliseconds. The player sees a quick slide rather than a snap.
- **Snap when it is large.** Past a threshold (Rift Raiders uses 4 studs), smoothing looks worse than snapping, because the player watches their character slide through a wall. Snap, and play a small effect so it reads as intentional.

Server authority's own prediction applies corrections for you; the same advice applies to effects you draw on top, such as a camera that follows the character. Smooth the camera, and the character's corrections become far less noticeable.

## 8.6 Other entities: interpolation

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

## 8.7 Knowing the server's time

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

## 8.8 Putting it together for drones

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

## 8.9 Common mistakes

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

## Exercises

1. **Adaptive redundancy.** Change the lab so the client repeats every unacknowledged input, up to 10, instead of a fixed number. Run the 30 percent loss scenario and report guesses and corrections. What does this cost in bandwidth, in inputs per message, at 200 ms round trip?
2. **Visual smoothing.** Write `Smoother.new(decaySeconds, snapDistance)` with `correct(oldPos, newPos)` and `offset(dt)` so that a correction of under `snapDistance` is drawn as an offset decaying to zero over `decaySeconds`, and a larger one snaps. Test both.
3. **Interpolation delay.** Using `NetSim` with 50 ms jitter and 5 percent loss, push snapshots at 20 per second into interpolators with delays of 50, 100 and 150 ms, and count frames (at 60 per second) where the interpolator had to extrapolate. Which delay would you ship?
4. **Speed exploit.** Remove the "at most three inputs per tick" cap from the lab and write a client that sends nothing for one second, then all 60 inputs at once. Show what happens to its position on the server, and why the cap fixes it.
5. **Clock drift.** Real clocks drift: a client's clock may run 0.01 percent fast. Extend the `ClockSync` test so the client's clock drifts and samples continue for 10 minutes. Does keeping only the last 16 samples handle it? Explain.
