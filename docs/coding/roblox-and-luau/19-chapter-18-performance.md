# Chapter 18: Performance


Most Roblox players are on phones, many of them several years old, on mobile networks. A game that runs smoothly on your PC can stutter, overheat or run out of memory on theirs. This chapter shows how to measure where time and memory go, then the fixes that matter most on Roblox: less per-frame work, streaming, lighter rendering, less network traffic, no leaks, and parallel and native code where they help.

## 18.1 Measure first

Never optimise on a guess. Roblox gives you good tools:

- **Developer Console** (F9 in a running game, or `/console` in chat). Its tabs show client and server logs, memory by category, network traffic, and script activity. The server-side views are available to you in your own live servers.
- **MicroProfiler** (Ctrl+Alt+F6 on Windows, Cmd+Option+F6 on Mac). A frame-by-frame timeline of what the engine did: physics, rendering, scripts, each labelled. Spikes show as tall bars; pause and click into one to see what took the time. Wrap your own code in `debug.profilebegin("Label")` and `debug.profileend()` to make it show up by name.
- **Script Profiler** (in the Developer Console) samples which functions use CPU over a period.
- **Studio's Device emulator** previews screen sizes but not phone performance. Test on a real low-end phone before you ship. It is the single most useful performance test you can run.

Measure in a realistic situation: a full server, a long session, the busiest part of your map.

## 18.2 Frame budgets

At 60 frames per second each frame has about 16.7 milliseconds for everything: input, scripts, physics, rendering. On the server, script time shows as lag for everyone (late physics, delayed responses, rubber-banding). The common script mistakes:

- **One `Heartbeat` connection per object.** A thousand connections cost far more than one connection that loops over a thousand objects, because each connection has overhead. Group per-frame work in one handler per system, as `ShardVisuals` does.
- **Polling instead of events.** `while true do if door.Open then ... end task.wait() end` checks sixty times a second for something that changes once a minute. Listen for the change.
- **Doing every-frame what could be done every few frames.** Shard pickups check ten times a second, not sixty, and nobody notices. Spread expensive work (such as AI path updates) across frames: update a fifth of the enemies each frame.
- **Scanning the world in Luau.** `for _, part in workspace:GetDescendants()` every frame is slow. Use spatial queries (`GetPartBoundsInRadius`), tags (`CollectionService`) or your own lists.
- **Creating and destroying many instances quickly.** Instance creation is not free. For bullets, effects and similar short-lived objects, keep a pool and reuse them.

## 18.3 Streaming

With `Workspace.StreamingEnabled` on (the default for new places), each client receives only the parts of the world near it, and the engine streams regions in and out as players move. Big maps load faster, use less memory on phones, and render less. The cost is that **client code cannot assume a part in Workspace exists**.

The settings that matter:

| Setting | Meaning |
| --- | --- |
| `StreamingTargetRadius` | How far around the player the engine tries to keep streamed in. |
| `StreamingMinRadius` | The area streamed in with highest priority. |
| `StreamOutBehavior` | Whether to stream out only under memory pressure or opportunistically. |
| `Model.ModelStreamingMode` | Per model: `Default`, `Atomic` (all parts stream together), `Persistent` (always present), `PersistentPerPlayer`. |

Rules for streaming-safe client code:

- Use `WaitForChild` for things that will stream in, and handle them disappearing again.
- React to instances arriving and leaving with `CollectionService` signals (`GetInstanceAddedSignal`, `GetInstanceRemovedSignal`) or `ChildAdded`. Tags survive streaming, which makes them the natural fit.
- Make models that must arrive whole `Atomic`, and the few things every client always needs (the shop stand the shop prompt lives on) `Persistent`.
- When the server teleports a player, call `player:RequestStreamAroundAsync(position)` first so the destination is loaded when they arrive.

Shard Rush's `ShardVisuals` controller already follows these rules: it handles shards through tag signals, and a shard streaming out simply leaves its table. Mark the shard templates `Atomic` so the model and its part arrive together, and the `Arena` model's shop stand `Persistent` so `ShopController`'s `WaitForChild` always succeeds.

## 18.4 Rendering

What the client draws is often the biggest cost on phones:

- **Part and instance count.** Fewer, larger parts beat many small ones. Combine decoration into meshes.
- **Mesh detail.** `MeshPart.RenderFidelity` set to `Automatic` lets the engine use lower detail at a distance. Keep triangle counts modest.
- **Textures.** Large textures eat memory. Reuse textures across meshes, and do not use a 1024-pixel texture for something the size of a coin.
- **Shadows.** Turn off `CastShadow` on small or numerous parts (such as shards and particles); shadow casting has a real per-part cost.
- **Transparency.** Many overlapping transparent parts are expensive to draw. Avoid large stacks of semi-transparent glass, fog parts and beams.
- **Effects.** `ParticleEmitter` rates add up. A thousand particles from twenty emitters is heavy on a phone; keep rates low and lifetimes short.
- **Lighting.** Roblox scales lighting quality to the device automatically, but `Future` lighting with many shadow-casting lights still costs more than `ShadowMap` with a few.

## 18.5 Network

Every replicated change costs bandwidth for every client that receives it. A server that changes many properties every frame floods the network, and players on mobile connections feel it as lag.

- **Animate on clients.** Spinning, bobbing, tweening decorations: do these locally (Chapter 10's `ShardVisuals`, Chapter 14's tweens).
- **Send less, less often.** Send ids, not tables of data; send state changes, not continuous streams; and when you must stream, use `UnreliableRemoteEvent` and a modest rate.
- **Batch.** Ten events in one frame can be one event with a list.
- **Watch the Network tab** of the Developer Console. It shows data sent and received per second; investigate anything climbing steadily.

Physics replication of unanchored parts is also network traffic. A pile of a hundred loose crates that players kick around costs bandwidth for every crate in motion. Anchor what does not need to move.

## 18.6 Memory leaks

A *leak* is memory that should have been freed but is still referenced. Leaks make long-running servers slow down and eventually crash, and they make phones close your game. The usual sources on Roblox:

- **Connections never disconnected.** A connection to an event on an instance that outlives the handler's purpose keeps the handler, and everything it captures, alive. `Destroy()` disconnects connections on the destroyed instance, but not connections on *other* instances (such as `RunService.Heartbeat` or a player) that your handler made.
- **Tables keyed by players or instances.** `local data = {}` with `data[player] = ...` keeps every player who ever joined unless you remove them in `PlayerRemoving`. Every service in this book that keys a table by player clears it there; check yours do too.
- **Instances removed but not destroyed.** `instance.Parent = nil` keeps it in memory with its connections if anything still references it. Use `Destroy()`.
- **Caches without limits.** A cache of player names fetched for the leaderboard should have a size limit or an expiry.

A *cleanup object* (the community calls them Maids, Janitors or Troves) makes cleanup systematic: everything you create for a purpose goes into one object, and one call cleans it all up.

```lua
--!strict
-- Studio · ReplicatedStorage/Shared/Cleanup
export type Cleanup = {
	add: <T>(self: Cleanup, item: T) -> T,
	clean: (self: Cleanup) -> (),
}

local Cleanup = {}

function Cleanup.new(): Cleanup
	local items: { any } = {}
	local cleanup = {}

	function cleanup.add<T>(_self: Cleanup, item: T): T
		table.insert(items, item)
		return item
	end

	function cleanup.clean(_self: Cleanup)
		-- Clean in reverse order of creation, like unwinding a stack.
		for i = #items, 1, -1 do
			local item: any = items[i]
			local kind = typeof(item)
			if kind == "RBXScriptConnection" then
				item:Disconnect()
			elseif kind == "Instance" then
				item:Destroy()
			elseif kind == "function" then
				item()
			elseif kind == "thread" then
				pcall(task.cancel, item)
			elseif type(item) == "table" and type(item.clean) == "function" then
				item:clean()
			end
			items[i] = nil
		end
	end

	return cleanup :: Cleanup
end

return Cleanup
```

Use one per character life, per round or per open menu:

```lua
--!strict
-- Studio · a per-character cleanup
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Cleanup = require(game:GetService("ReplicatedStorage").Shared.Cleanup)

Players.PlayerAdded:Connect(function(player)
	local life = Cleanup.new()
	player.CharacterAdded:Connect(function(character)
		life:clean()                -- end everything from the previous life
		life:add(RunService.Heartbeat:Connect(function()
			-- per-frame work for this character
		end))
		life:add(function()
			print(`{player.Name}'s life ended`)
		end)
	end)
	player.AncestryChanged:Connect(function()
		if player.Parent == nil then
			life:clean()            -- the player left
		end
	end)
end)
```

## 18.7 Parallel Luau

Roblox can run Luau on several CPU cores at once with *Parallel Luau*. Scripts placed under an `Actor` instance can switch into a parallel phase with `task.desynchronize()` (or connect with `signal:ConnectParallel(handler)`), do heavy computation there, then return to the serial phase with `task.synchronize()` to change the world.

Rules to respect:

- In the parallel phase you may read most properties but not write them, and you may not call most methods that change the world. Each API is labelled with its thread safety (Unsafe, Read Parallel, Local Safe, Safe) in the reference. Anything unlabelled is Unsafe.
- `require` cannot be called in a parallel phase; require modules at the top, in the serial phase.
- Scripts in the same actor run one after another, not at once. Real parallelism needs several actors, split by unit of work (one actor per AI agent group, per terrain chunk).
- Actors communicate with `Actor:SendMessage(topic, ...)` and `Actor:BindToMessage`/`BindToMessageParallel`, or through a `SharedTable`, which several actors can read and update without copying.

Good fits: pathfinding and AI decisions for many agents, procedural generation, many raycasts for validation. Poor fits: code that mostly changes instances, which must happen serially anyway.

## 18.8 Native code

A `--!native` comment at the top of a script (or `@native` before a function) asks the engine to compile that code to machine code instead of interpreting bytecode. It speeds up computation-heavy Luau (maths, buffer processing, tight loops) often by a large factor, and does little for code that mostly calls engine APIs. Native compilation uses more memory, and Roblox limits how much code can be compiled, so apply it to the hot modules you have measured, not everywhere. Type annotations help the native compiler generate better code for `number` and `vector` maths.

## 18.9 Shard Rush: a performance pass

Apply the chapter to the game:

1. **Cap and pool shards.** `MAX_SHARDS` is 30. Instead of `Clone()` and `Destroy()` for each, keep collected shards in `ServerStorage` and reuse them (Exercise 2).
2. **Shards cast no shadows and have no collisions.** In the templates, set `CastShadow`, `CanCollide` and `CanTouch` off; leave `CanQuery` on, because the pickup query needs it.
3. **One visual loop.** `ShardVisuals` already moves every shard in one `PreRender` handler.
4. **Streaming.** Templates `Atomic`, the shop stand `Persistent`.
5. **Network.** Shard pickups send one small event (`player, amount, position`) per pickup. If a magnet player collects ten shards at once, batch them into one event (Exercise 3).
6. **Leaks.** Every per-player table is cleared in `PlayerRemoving`. Check with a long test: Developer Console memory should level off, not climb.

## 18.10 Setting a performance budget

Decide limits before content grows, and check them as you build:

| Budget | Example target for Shard Rush | How to check |
| --- | --- | --- |
| Server script time per frame | A small fraction of the frame on a full server | MicroProfiler (server), `debug.profilebegin` labels |
| Client frame rate on a low-end phone | Steady 30+ fps, 60 on mid-range | A real device, Developer Console |
| Client memory | Well within what older phones allow; no steady growth | Developer Console memory tab over a 20-minute session |
| Network | Low, steady receive rate per client | Developer Console network tab |
| Instance count in the arena | A few thousand parts at most | `#workspace:GetDescendants()` in the command bar |

The numbers depend on your game; the habit of checking them after each feature is what matters. A feature that blows the budget gets optimised (or cut) before the next feature lands, while it is fresh in your mind.

## 18.11 Memory on phones

Phones are the first to run out of memory, and Roblox closes the game when it does, which looks like a crash to the player. The biggest consumers, in rough order:

1. **Textures and images.** Every unique image is held in memory. Reuse textures, keep sizes appropriate, and avoid dozens of large decals.
2. **Meshes.** Unique meshes and high triangle counts. Reuse meshes (a forest of the same three trees, rotated and scaled, costs little).
3. **Sounds.** Long uncompressed music tracks; load music on demand, not all at once.
4. **Instances.** Tens of thousands of parts, especially unstreamed ones.
5. **Script memory.** Leaked tables and connections (section 18.6).

Streaming (section 18.3) is the largest single lever for big maps, because it keeps distant content out of memory entirely.

## 18.12 Common mistakes

- **Optimising without measuring.** You will optimise the wrong thing.
- **One connection per object** to `Heartbeat` or `PreRender`.
- **Server-side cosmetic animation** that floods replication.
- **Unbounded tables** keyed by players, instances or requests.
- **`while true do ... task.wait() end` polling** for things that have events.
- **Thousands of tiny parts** where a few meshes would do.
- **Testing only on a fast PC.**

## Exercises

1. Wrap `ShardService`'s pickup step in `debug.profilebegin("ShardPickups")` and `debug.profileend()`, run a test with several players, and find the label in the MicroProfiler. Roughly how long does it take per check?
2. Write a `ShardPool` with `take(): Model` and `give(shard: Model)`. Given shards are parented to `ServerStorage` and reused by `take`. What must you reset on a reused shard?
3. Change `ShardService` to collect all shards for a player in one check into a list and fire one `ShardCollected` event with the list. Update the client to handle a list.
4. Find the leak: a client controller connects `localPlayer.CharacterAdded` and, inside it, connects `RunService.PreRender` to update a health bar. What grows every respawn, and how does `Cleanup` fix it?
5. Shard Rush's arena is small. Describe what you would change in `ShardVisuals` and the shop if the map grew ten times larger with streaming on.
6. Write a server command (for your own `UserId` only) that prints, for the current server: the number of players, the number of instances in Workspace, the number of shards, the number of active Scavengers (Chapter 12) and the server's memory usage from `Stats:GetTotalMemoryUsageMb()`. Run it every few minutes during a long test and look for growth.
7. The arena gets a decorative forest of 400 trees, each made of 30 parts. Estimate the instance count, then describe two ways to cut it by at least 90% without changing how the forest looks from a distance.
