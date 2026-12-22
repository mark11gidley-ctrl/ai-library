# Chapter 5: The data model, instances and services


Everything in a Roblox game is an *instance*: an object of some engine class, living in one big tree called the data model. Parts, scripts, players, sounds, lights and user interface are all instances. Learning to find, create, change and listen to instances is most of day-to-day Roblox programming.

## 5.1 The tree

The root is `game`, an instance of class `DataModel`. Its children are *services*: singleton instances that each own a part of the engine. Below them are the instances you make. The Explorer window shows this tree.

Every instance has a few properties in common:

- `Name`: a string you choose. Names need not be unique; `Part` is a common name.
- `ClassName`: the engine class, such as `"Part"`. Read-only.
- `Parent`: the instance above it in the tree, or `nil` if it is not in the tree. Setting `Parent` moves the instance.

An instance outside the tree (with `Parent = nil`) exists in memory but does nothing visible: a part is not drawn or simulated, a script does not run. Putting an instance under `workspace` makes it part of the 3D world.

## 5.2 The services you will use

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
| `TweenService` | Smooth animation of properties (Chapter 14). |
| `UserInputService` | Raw keyboard, mouse, touch and gamepad input (Chapter 11). |
| `CollectionService` | Tags on instances (section 5.7). |
| `DataStoreService`, `MemoryStoreService` | Saved and shared data (Chapter 15). |
| `MarketplaceService` | Purchases (Chapter 17). |
| `TextService`, `TextChatService` | Text filtering and chat. |

Get each with `game:GetService("Name")` once, at the top of a script, and keep it in a local named after the service.

## 5.3 Finding instances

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

## 5.4 Creating, cloning and destroying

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

## 5.5 Properties and events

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
| `part.Touched` / `TouchEnded` | A physics contact starts or ends (Chapter 10). |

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

## 5.6 Attributes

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

## 5.7 Tags and CollectionService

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

## 5.8 Replication rules for the tree

What a client sees of the tree follows simple rules:

- Changes the **server** makes to `Workspace`, `ReplicatedStorage`, `ReplicatedFirst`, `Lighting`, `Players` and the player-specific folders replicate to clients.
- `ServerStorage` and `ServerScriptService` never replicate.
- Changes a **client** makes stay on that client. A client that deletes a wall deletes it only for itself. (Physics of parts the client owns, such as its own character, is the exception; Chapter 10.)
- With **StreamingEnabled** on (the default for new places), clients receive only the parts of `Workspace` near them, and parts stream in and out as the player moves. Client code must never assume a distant part exists (Chapter 18).

These rules are why templates players must not see belong in `ServerStorage`, and why the server must create anything all players should see.

## 5.9 Shard Rush: spawning shards

Build three shard templates in Studio and put them in `ServerStorage/ShardTemplates`: `Common`, `Rare` and `Epic`. Each is a `Model` with a neon part as its `PrimaryPart`. Give each model a `Value` attribute (1, 5 and 25) and the tag `Shard`.

The spawner picks a template by weight, using the tested `WeightedPick` module from Chapter 19's suite (put it in `ReplicatedStorage/Shared`), and places the copy at a random point on the arena floor:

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

The floor's rotation is ignored here (the arena floor is flat and unrotated); Chapter 10 shows how to use `CFrame` to handle rotated surfaces. Chapter 6 adds the server entry script that calls `ShardSpawner.start()`.

## 5.10 Studio walkthrough: building the shard templates

Step by step, in Studio:

1. **Create the folder.** In the Explorer, right-click **ServerStorage**, choose **Insert Object ⟩ Folder**, and name it `ShardTemplates`.
2. **Make the gem.** On the **Home** tab, insert a **Part** into Workspace. In Properties set `Shape` to `Ball`, `Size` to `1.5, 1.5, 1.5`, `Material` to `Neon`, `Color` to a light blue, `Anchored` on, `CanCollide` off, `CanTouch` off and `CastShadow` off. Leave `CanQuery` on: Chapter 8's pickup query needs it.
3. **Add a glow.** Insert a `PointLight` into the part with `Range` 8 and the same colour. Optionally add a `ParticleEmitter` with a low `Rate` for sparkle.
4. **Make it a model.** Select the part and press Ctrl+G (Cmd+G on Mac) to group it into a `Model`. In the model's Properties, set `PrimaryPart` to the part (click the property, then click the part in the Explorer).
5. **Configure.** In the model's Properties, under **Attributes**, click **Add Attribute**: name `Value`, type `number`, value `1`. Under **Tags**, add `Shard`.
6. **Set streaming behaviour.** Set the model's `ModelStreamingMode` to `Atomic`, so it always arrives on clients whole (Chapter 18).
7. **Name and store it.** Rename the model `Common` and drag it into `ServerStorage/ShardTemplates`.
8. **Make the others.** Duplicate it (Ctrl+D) twice, rename to `Rare` and `Epic`, change their colours (purple, gold), sizes (2 and 2.5) and `Value` attributes (5 and 25).

Templates now carry their own configuration. A designer can retune values without touching code.

## 5.11 Useful instance members you have not met yet

| Member | Use |
| --- | --- |
| `instance:GetFullName()` | A path like `Workspace.Arena.Floor`, ideal in log messages |
| `instance:IsDescendantOf(ancestor)` | Is it inside that container? (Security checks: is this part really in `workspace.Shops`?) |
| `instance:FindFirstChild(name, true)` | The second argument searches all descendants, not just children |
| `instance:GetAttributes()` | Every attribute as a dictionary |
| `instance.Archivable` | If false, `Clone()` skips it; useful for runtime-only objects |
| `instance:ClearAllChildren()` | Destroys every child |
| `Instance.fromExisting(other)` | A new instance copying another's properties, without its children |
| `model:GetBoundingBox()` | A model's bounding `CFrame` and size, for placing and fitting |
| `model:ScaleTo(factor)` | Scales a whole model uniformly |

## 5.12 Common mistakes

- **Setting `Parent` first.** Setting properties after parenting makes the engine process (and replicate) each change separately. Parent last.
- **Using dot access for children that may not exist.** `workspace.Arena` errors if Arena is missing, and quietly finds a *property* if one has that name. Prefer `FindFirstChild`/`WaitForChild`.
- **Forgetting that names are not unique.** `FindFirstChild("Part")` returns whichever `Part` comes first. Give important objects distinct names, or use tags.
- **Holding references to destroyed instances.** A destroyed instance still exists in your table; using it errors or silently does nothing. Remove it from your tables when it is destroyed (`Destroying` or tag removal signals).
- **Polling `GetChildren` in a loop.** Use `ChildAdded`/`ChildRemoved` or tags instead.
- **Using `Changed` for everything.** It fires for every property. Use `GetPropertyChangedSignal("Specific")`.

## Exercises

1. Write a function `countParts(root: Instance): number` that counts every `BasePart` under `root` at any depth.
2. A script does `workspace.Arena.Floor.Color = Color3.new(1, 0, 0)` on the client and the line errors with "Arena is not a valid member of Workspace". Give two possible reasons and the fix for each.
3. Make every part tagged `Spinner` rotate slowly, using one server script, `CollectionService` and `RunService.Heartbeat`. Make sure a spinner that is destroyed stops being updated.
4. Why should shard templates live in `ServerStorage` rather than `ReplicatedStorage` in Shard Rush? When would `ReplicatedStorage` be the better choice?
5. Replace the infinite `while true` loop in `ShardSpawner.start` with a design that spawns a new shard only when one is collected (destroyed). Which events would you use?
6. Write `cloneFromTemplate(name: string, cframe: CFrame): Model?` for Shard Rush that finds the template in `ServerStorage/ShardTemplates`, clones it, pivots it and parents it to `workspace.Shards`, returning `nil` (and warning) if the template does not exist.
7. A teammate's spawner sets `shard.Parent = workspace.Shards` and then sets its `Position`, `Color` and `Value` attribute. Explain what is wasteful, and how a client might briefly see something wrong.
