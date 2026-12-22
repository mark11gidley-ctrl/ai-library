# Chapter 4: The data model, instances and services


Everything in a Roblox game is an *instance*: an object of some engine class, living in one big tree called the data model. Parts, scripts, players, sounds, lights and user interface are all instances. Learning to find, create, change and listen to instances is most of day-to-day Roblox programming.

## 4.1 The tree

The root is `game`, an instance of class `DataModel`. Its children are *services*: singleton instances that each own a part of the engine. Below them are the instances you make. The Explorer window shows this tree.

Every instance has a few properties in common:

- `Name`: a string you choose. Names need not be unique; `Part` is a common name.
- `ClassName`: the engine class, such as `"Part"`. Read-only.
- `Parent`: the instance above it in the tree, or `nil` if it is not in the tree. Setting `Parent` moves the instance.

An instance outside the tree (with `Parent = nil`) exists in memory but does nothing visible: a part is not drawn or simulated, a script does not run. Putting an instance under `workspace` makes it part of the 3D world.

## 4.2 The services you will use

| Service | What it owns |
| --- | --- |
| `Workspace` | The 3D world: parts, models, terrain, the camera. Also available as the `workspace` global. |
| `Players` | One `Player` instance per connected player, and events for joining and leaving. |
| `ReplicatedStorage` | Objects both server and clients can see but which are not in the world: shared modules, remotes, templates. |
| `ServerStorage` | Server-only objects. Clients never receive them. Templates and secrets go here. |
| `ServerScriptService` | Server scripts. Clients never receive them. |
| `StarterPlayer` | Templates copied into each player: `StarterPlayerScripts`, `StarterCharacterScripts`. |
| `StarterGui` | User interface copied into each player's `PlayerGui` when they spawn. |
| `Lighting` | Time of day, sky, atmosphere and post-processing effects. |
| `SoundService` | Global audio settings and sound groups. |
| `RunService` | Frame events (`Heartbeat`, `PreSimulation`, `PreRender`) and whether code is on the server or client. |
| `TweenService` | Smooth animation of properties (Chapter 11). |
| `UserInputService` | Raw keyboard, mouse, touch and gamepad input (Chapter 9). |
| `CollectionService` | Tags on instances (section 4.7). |
| `DataStoreService`, `MemoryStoreService` | Saved and shared data (Chapter 12). |
| `MarketplaceService` | Purchases (Chapter 13). |
| `TextService`, `TextChatService` | Text filtering and chat. |

Get each with `game:GetService("Name")` once, at the top of a script, and keep it in a local named after the service.

## 4.3 Finding instances

You can reach a child by dot notation, `workspace.Arena.Floor`, but it errors if the child does not exist and breaks silently if a property has the same name as a child. Prefer the methods:

| Method | Returns | Use when |
| --- | --- | --- |
| `FindFirstChild(name)` | `Instance?` | The child may be absent and you will handle that. |
| `WaitForChild(name, timeout?)` | `Instance` | The child will exist soon, typically on the client while replication arrives. |
| `FindFirstChildOfClass(className)` | `Instance?` | You want the first `Humanoid`, whatever its name. |
| `FindFirstChildWhichIsA(className)` | `Instance?` | As above, but subclasses count (`BasePart` matches `Part`, `MeshPart`...). |
| `FindFirstAncestorOfClass(className)` | `Instance?` | You have a part and want the `Model` that contains it. |
| `GetChildren()` | `{Instance}` | Every direct child. |
| `GetDescendants()` | `{Instance}` | Every instance below, at any depth. |

On the server, objects you placed in Studio exist before any script runs, so `FindFirstChild` is enough. On the client, the world streams in over the network, so client code should `WaitForChild` anything it needs at startup. `WaitForChild` without a timeout waits forever and prints a warning after five seconds, which is how you notice a typo in a name.

## 4.4 Creating, cloning and destroying

`Instance.new(className)` creates an instance. Set its properties first and its `Parent` last, so the engine does not process every intermediate change:

```lua
-- Studio · ServerScriptService/MakeShard (example)
local function makeShard(position: Vector3): Part
	local shard = Instance.new("Part")
	shard.Name = "Shard"
	shard.Shape = Enum.PartType.Ball
	shard.Size = Vector3.new(1.5, 1.5, 1.5)
	shard.Material = Enum.Material.Neon
	shard.Color = Color3.fromRGB(90, 200, 255)
	shard.Anchored = true
	shard.CanCollide = false
	shard.Position = position
	shard.Parent = workspace -- last
	return shard
end

makeShard(Vector3.new(0, 3, 0))
```

Building complicated objects in code is tedious. The usual approach is to build a *template* in Studio, keep it in `ServerStorage` (server-only) or `ReplicatedStorage` (if clients need it too), and `Clone()` it:

```lua
-- Studio · cloning a template
local ServerStorage = game:GetService("ServerStorage")
local template = ServerStorage.ShardTemplates:WaitForChild("Common") :: Model

local copy = template:Clone()
copy:PivotTo(CFrame.new(10, 3, 0)) -- moves a whole model by its pivot
copy.Parent = workspace.Shards
```

`Destroy()` removes an instance for good: it sets `Parent` to `nil`, locks it so it cannot be reparented, disconnects every connection on it and its descendants, and destroys all its descendants too. Always destroy instances you are finished with rather than just setting `Parent = nil`, or their connections keep memory alive. To destroy something later, use `task.delay(seconds, instance.Destroy, instance)`, or the older `Debris` service.

## 4.5 Properties and events

Properties are read and written like table fields. Every property has a type, shown in the Properties window and in autocomplete. Setting a property to the wrong type errors at runtime (and the type checker warns first).

Instances expose events. Some you will meet often:

| Event | Fires when |
| --- | --- |
| `instance.ChildAdded` / `ChildRemoved` | A child is added or removed. |
| `instance.DescendantAdded` | Anything is added at any depth below. |
| `instance.AncestryChanged` | The instance moves in the tree. |
| `instance.Destroying` | `Destroy()` is called on it. |
| `instance:GetPropertyChangedSignal("Name")` | That property changes. |
| `instance.Changed` | Any property changes (noisy; avoid). |
| `part.Touched` / `TouchEnded` | A physics contact starts or ends (Chapter 8). |

`Connect` returns an `RBXScriptConnection`. Call `:Disconnect()` on it when you no longer need it. `:Once(handler)` connects for one firing only. `:Wait()` yields until the next firing and returns its arguments.

```lua
-- Studio · listening to a property
local Lighting = game:GetService("Lighting")

local connection = Lighting:GetPropertyChangedSignal("ClockTime"):Connect(function()
	print(`It is now {Lighting.ClockTime} o'clock`)
end)

task.delay(30, function()
	connection:Disconnect() -- stop listening after 30 seconds
end)
```

Event handlers may run *deferred*: in places with `Workspace.SignalBehavior` set to `Deferred` (the template default and the recommended setting), handlers do not run the instant the event fires but at the next resumption point in the same frame. Do not write code that fires an event and then immediately reads a variable the handler sets. The deferred behaviour is faster and avoids subtle re-entrancy bugs; just do not rely on handlers being instant.

## 4.6 Attributes

*Attributes* are custom properties you attach to any instance: numbers, strings, booleans, `Vector3`s, `Color3`s and a few other data types. They show in the Properties window, can be edited in Studio, replicate from server to client like real properties, and fire change events.

```lua
-- Studio · attributes on a shard
local shard = workspace.Shards:FindFirstChild("Shard")
if shard then
	shard:SetAttribute("Value", 5)
	shard:SetAttribute("Rarity", "rare")

	print(shard:GetAttribute("Value")) --> 5
	shard:GetAttributeChangedSignal("Value"):Connect(function()
		print("value is now", shard:GetAttribute("Value"))
	end)
end
```

Attributes are the right home for small, per-instance configuration that designers tune in Studio: a shard's value, a door's required key, a pad's cooldown. They replace the old habit of putting `IntValue` and `StringValue` objects inside parts.

## 4.7 Tags and CollectionService

A *tag* is a string label on an instance. Any instance can carry any number of tags, set in Studio's Properties window or with `instance:AddTag("Shard")`. `CollectionService` finds tagged instances and tells you when tags appear and disappear:

```lua
-- Studio · one handler for every tagged instance
local CollectionService = game:GetService("CollectionService")

local function setUpLavaPart(part: Instance)
	if not part:IsA("BasePart") then
		return
	end
	part.Touched:Connect(function(hit)
		local humanoid = hit.Parent and hit.Parent:FindFirstChildOfClass("Humanoid")
		if humanoid then
			humanoid.Health = 0
		end
	end)
end

for _, part in CollectionService:GetTagged("Lava") do
	setUpLavaPart(part)
end
CollectionService:GetInstanceAddedSignal("Lava"):Connect(setUpLavaPart)
```

Tag every lava part in your map with `Lava` and one script handles them all, including lava created later. This is the pattern Roblox's own guidance recommends instead of copying a script into each part: one module, many tagged instances.

## 4.8 Replication rules for the tree

What a client sees of the tree follows simple rules:

- Changes the **server** makes to `Workspace`, `ReplicatedStorage`, `ReplicatedFirst`, `Lighting`, `Players` and the player-specific folders replicate to clients.
- `ServerStorage` and `ServerScriptService` never replicate.
- Changes a **client** makes stay on that client. A client that deletes a wall deletes it only for itself. (Physics of parts the client owns, such as its own character, is the exception; Chapter 8.)
- With **StreamingEnabled** on (the default for new places), clients receive only the parts of `Workspace` near them, and parts stream in and out as the player moves. Client code must never assume a distant part exists (Chapter 14).

These rules are why templates players must not see belong in `ServerStorage`, and why the server must create anything all players should see.

## 4.9 Shard Rush: spawning shards

Build three shard templates in Studio and put them in `ServerStorage/ShardTemplates`: `Common`, `Rare` and `Epic`. Each is a `Model` with a neon part as its `PrimaryPart`. Give each model a `Value` attribute (1, 5 and 25) and the tag `Shard`.

The spawner picks a template by weight, using the tested `WeightedPick` module from Chapter 15's suite (put it in `ReplicatedStorage/Shared`), and places the copy at a random point on the arena floor:

```lua
--!strict
-- Studio · ServerScriptService/Services/ShardSpawner (first version)
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local WeightedPick = require(ReplicatedStorage.Shared.WeightedPick)

local templates = ServerStorage:WaitForChild("ShardTemplates")
local floor = workspace:WaitForChild("Arena"):WaitForChild("Floor") :: BasePart
local shardFolder = workspace:WaitForChild("Shards")

local MAX_SHARDS = 30
local rng = Random.new()

local weights = {
	{ value = "Common", weight = 80 },
	{ value = "Rare", weight = 18 },
	{ value = "Epic", weight = 2 },
}

local function randomFloorPoint(): Vector3
	local half = floor.Size / 2 - Vector3.new(4, 0, 4) -- keep away from the walls
	local offset = Vector3.new(rng:NextNumber(-half.X, half.X), half.Y + 2, rng:NextNumber(-half.Z, half.Z))
	return floor.Position + offset
end

local function spawnOne()
	local name = WeightedPick.pick(weights, function()
		return rng:NextNumber()
	end)
	local shard = (templates:FindFirstChild(name) :: Model):Clone()
	shard:PivotTo(CFrame.new(randomFloorPoint()))
	shard.Parent = shardFolder
end

local ShardSpawner = {}

function ShardSpawner.start()
	task.spawn(function()
		while true do
			if #shardFolder:GetChildren() < MAX_SHARDS then
				spawnOne()
			end
			task.wait(0.5)
		end
	end)
end

return ShardSpawner
```

The floor's rotation is ignored here (the arena floor is flat and unrotated); Chapter 8 shows how to use `CFrame` to handle rotated surfaces. Chapter 5 adds the server entry script that calls `ShardSpawner.start()`.

## Exercises

1. Write a function `countParts(root: Instance): number` that counts every `BasePart` under `root` at any depth.
2. A script does `workspace.Arena.Floor.Color = Color3.new(1, 0, 0)` on the client and the line errors with "Arena is not a valid member of Workspace". Give two possible reasons and the fix for each.
3. Make every part tagged `Spinner` rotate slowly, using one server script, `CollectionService` and `RunService.Heartbeat`. Make sure a spinner that is destroyed stops being updated.
4. Why should shard templates live in `ServerStorage` rather than `ReplicatedStorage` in Shard Rush? When would `ReplicatedStorage` be the better choice?
5. Replace the infinite `while true` loop in `ShardSpawner.start` with a design that spawns a new shard only when one is collected (destroyed). Which events would you use?
