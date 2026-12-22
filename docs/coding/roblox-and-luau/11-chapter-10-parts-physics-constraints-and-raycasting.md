# Chapter 10: Parts, physics, constraints and raycasting


Roblox's world is made of parts simulated by a built-in physics engine. This chapter covers the maths of positions and rotations (`Vector3` and `CFrame`), how the engine groups parts into assemblies and who simulates them, constraints that join and drive parts, collision groups, and the spatial queries (raycasts and overlap tests) that game logic uses constantly.

## 10.1 Parts

`BasePart` is the parent class of everything physical: `Part` (blocks, balls, cylinders, wedges), `MeshPart` (imported 3D models), `UnionOperation` (solid-modelled shapes), `TrussPart` and others. Their most-used properties:

| Property | Meaning |
| --- | --- |
| `Size` | Dimensions in studs (`Vector3`). One stud is about 28 cm, by Roblox's convention for avatars. |
| `Position`, `Orientation` | Where the centre is, and its rotation in degrees. Convenient to read; set `CFrame` instead when you set both. |
| `CFrame` | Position and rotation together (section 10.2). |
| `Anchored` | If true, physics never moves the part. Floors, walls and most decoration are anchored. |
| `CanCollide` | Whether other parts bump into it. |
| `CanTouch` | Whether `Touched` events fire for it. |
| `CanQuery` | Whether raycasts and spatial queries see it. |
| `Massless`, `CustomPhysicalProperties` | Mass and material physics (density, friction, elasticity). |
| `Transparency`, `Color`, `Material`, `Reflectance` | Appearance. |
| `AssemblyLinearVelocity`, `AssemblyAngularVelocity` | Velocity of the part's whole assembly. |

Turning off `CanCollide`, `CanTouch` and `CanQuery` on parts that need none of them (decoration, invisible markers) saves the engine work.

## 10.2 Vector3 and CFrame

`Vector3` is an immutable 3D vector with the usual operators (`+`, `-`, `*` by a number or another vector, `/`) and properties `X`, `Y`, `Z`, `Magnitude` and `Unit` (the vector scaled to length 1). `Vector3.zero`, `Vector3.one`, `Vector3.xAxis`, `yAxis`, `zAxis` are constants. Methods include `Dot`, `Cross`, `Lerp`, `Max`, `Min`, `Abs` and `FuzzyEq`.

`CFrame` ("coordinate frame") holds a position and a rotation. It is how you place and orient things:

```lua
-- Studio · CFrame basics
local part = workspace:WaitForChild("Arena"):WaitForChild("Floor") :: BasePart

local a = CFrame.new(0, 10, 0)                         -- position only
local b = CFrame.new(0, 10, 0) * CFrame.Angles(0, math.rad(45), 0) -- then turned 45 degrees
local c = CFrame.lookAt(Vector3.new(0, 5, 0), Vector3.new(10, 5, 10)) -- at a point, facing another

print(b.Position, b.LookVector, b.RightVector, b.UpVector)

-- Multiplying CFrames composes them: "start at a, then move by b in a's own frame".
local inFront = part.CFrame * CFrame.new(0, 0, -5)    -- 5 studs in front of the part (-Z is forward)

-- Converting between world space and a part's local space.
local localOffset = part.CFrame:PointToObjectSpace(Vector3.new(3, 4, 5))
local backToWorld = part.CFrame:PointToWorldSpace(localOffset)
```

The rule to remember: `A * B` means "apply `B` relative to `A`". Order matters: `CFrame.new(0, 0, -5) * CFrame.Angles(0, math.rad(90), 0)` moves then turns; reversed, it turns then moves along the turned axis. In Roblox, a part's *forward* is its negative Z axis (`LookVector`).

For a model, use `model:GetPivot()` and `model:PivotTo(cframe)` rather than moving its parts one by one.

## 10.3 Assemblies, welds and the simulation

Parts joined by rigid joints form an *assembly* that moves as one body. A `WeldConstraint` between two parts joins them rigidly where they currently are:

```lua
-- Studio · welding a handle to a blade
local function weld(a: BasePart, b: BasePart)
	local constraint = Instance.new("WeldConstraint")
	constraint.Part0 = a
	constraint.Part1 = b
	constraint.Parent = a
end
```

An assembly with any anchored part does not move. Characters are assemblies of body parts joined by `Motor6D` joints, which animations drive (Chapter 14).

The engine simulates at a fixed internal rate and interpolates for rendering. Script code that moves parts by setting `CFrame` every frame works for anchored parts but fights the physics engine for unanchored ones. To move an unanchored body, apply forces and velocities through constraints (section 10.5) or set its velocity, and let physics do the rest.

## 10.4 Network ownership

To keep physics responsive, Roblox splits the simulation between server and clients. Each unanchored assembly has a *network owner* that simulates it and sends its state to everyone else:

- A player's character is owned by that player's client.
- Other unanchored assemblies are, by default, owned automatically: usually by the client of the nearest player, so things that player pushes react without delay, otherwise by the server.

The owner can move the assembly however it likes, which is a cheating route (Chapter 9). For anything gameplay-critical, such as a ball in a sports game, a vehicle in a race or a door that blocks a path, decide the owner yourself on the server:

```lua
-- Studio · server keeps ownership of a critical part
local ball = workspace:WaitForChild("Ball") :: BasePart
ball:SetNetworkOwner(nil)        -- nil means the server
-- ball:SetNetworkOwnershipAuto() would hand control back to the engine
```

A player-driven vehicle is usually given to its driver with `seat:SetNetworkOwner(player)` (on its root part) while they drive, then back to the server. The trade-off is always latency versus authority.

## 10.5 Constraints

Constraints connect parts through `Attachment`s and let the physics engine do the work. Some useful ones:

| Constraint | Effect |
| --- | --- |
| `WeldConstraint` | Rigid joint (no attachments needed). |
| `HingeConstraint` | Rotation about one axis: doors, wheels. Can act as a motor or servo. |
| `PrismaticConstraint` | Sliding along one axis: lifts, sliding doors. |
| `RopeConstraint`, `SpringConstraint`, `RodConstraint` | Flexible links. |
| `AlignPosition`, `AlignOrientation` | Pull a part towards a target position or rotation: floating platforms, carried objects. |
| `LinearVelocity`, `AngularVelocity` | Drive a part at a set velocity. |
| `VectorForce`, `Torque` | Apply a constant force or torque. |

A launch pad that flings players upward needs no constraint at all: set the assembly's velocity once, on the owner of the character. Because characters are owned by their clients, setting a character's velocity on the server may be overwritten by the client a moment later; the reliable pattern is to apply it on the client, from a client controller that listens for the pad touch. Exercise 3 builds it.

## 10.6 Collision groups

Collision groups decide which sets of parts collide with which. Register groups on the server, set which pairs collide, and assign parts by name:

```lua
-- Studio · ServerScriptService/Services/CollisionSetup
local PhysicsService = game:GetService("PhysicsService")

local CollisionSetup = {}

function CollisionSetup.init()
	PhysicsService:RegisterCollisionGroup("Shards")
	PhysicsService:RegisterCollisionGroup("Players")
	PhysicsService:CollisionGroupSetCollidable("Shards", "Players", false)
	PhysicsService:CollisionGroupSetCollidable("Shards", "Shards", false)
end

function CollisionSetup.putInGroup(model: Instance, group: string)
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("BasePart") then
			descendant.CollisionGroup = group
		end
	end
end

return CollisionSetup
```

Studio's **Collision Groups** editor (Model tab) sets the same thing visually. Groups are the clean way to let players walk through each other, keep projectiles from hitting their shooter, or stop pets from jostling their owners.

## 10.7 Raycasting

A *raycast* traces a line from an origin in a direction and reports the first part it hits. It is the workhorse of gameplay code: line of sight, weapon hits, ground detection, placing objects on surfaces.

```lua
--!strict
-- Studio · ground detection with a raycast
local function groundBelow(position: Vector3, ignore: { Instance }): (Vector3?, Vector3?)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	params.IgnoreWater = true

	local result = workspace:Raycast(position, Vector3.new(0, -100, 0), params)
	if result then
		return result.Position, result.Normal
	end
	return nil, nil
end
```

The direction's length is the ray's length: `Vector3.new(0, -100, 0)` looks 100 studs down. A `RaycastResult` has `Instance` (the part hit), `Position`, `Normal` (the surface direction at the hit), `Material` and `Distance`. If nothing is hit, `Raycast` returns `nil`.

`RaycastParams` controls what counts: `FilterType` is `Exclude` (ignore the listed instances and their descendants) or `Include` (consider only them); `CollisionGroup` limits hits to parts that collide with that group; `RespectCanCollide` skips non-colliding parts. Create the params once and reuse them rather than building new ones for every ray.

Thicker queries test a shape along a path: `workspace:Blockcast(cframe, size, direction, params)`, `workspace:Spherecast(position, radius, direction, params)` and `workspace:Shapecast(part, direction, params)`. They suit melee swings and projectiles with size.

## 10.8 Overlap queries and Touched

To ask "what is in this region right now", use overlap queries with `OverlapParams`:

- `workspace:GetPartBoundsInRadius(position, radius, params)`: parts whose bounding boxes touch a sphere. Fast and approximate; Shard Rush's pickups use it.
- `workspace:GetPartBoundsInBox(cframe, size, params)`: the same for a box.
- `workspace:GetPartsInPart(part, params)`: parts that truly overlap a part's geometry. Exact and slower.

`Touched` is event-based: it fires when physics detects contact. It is convenient for simple things, but it fires many times per contact, only for physically simulated contact (two anchored parts never touch), and is computed by whichever machine owns the moving part, so a client can produce touches for its own character. Prefer overlap queries on the server for anything worth cheating at.

## 10.9 Shard Rush: placing and animating shards

Two improvements. First, shards should sit on whatever is below them, so the arena can have ramps and platforms. The spawner raycasts down from above a random point and places the shard just above the hit:

```lua
--!strict
-- Studio · ShardSpawner: placing on the ground (replaces randomFloorPoint's use)
local floor = workspace:WaitForChild("Arena"):WaitForChild("Floor") :: BasePart
local shardFolder = workspace:WaitForChild("Shards")
local rng = Random.new()

local groundParams = RaycastParams.new()
groundParams.FilterType = Enum.RaycastFilterType.Exclude
groundParams.FilterDescendantsInstances = { shardFolder }

local function randomSpawnCFrame(): CFrame?
	local half = floor.Size / 2 - Vector3.new(4, 0, 4)
	local local2D = Vector3.new(rng:NextNumber(-half.X, half.X), 0, rng:NextNumber(-half.Z, half.Z))
	-- PointToWorldSpace handles a rotated floor correctly.
	local above = floor.CFrame:PointToWorldSpace(local2D) + Vector3.new(0, 50, 0)
	local result = workspace:Raycast(above, Vector3.new(0, -100, 0), groundParams)
	if result == nil or result.Normal.Y < 0.7 then
		return nil -- nothing below, or too steep to stand a shard on
	end
	return CFrame.new(result.Position + Vector3.new(0, 2, 0))
end
```

`result.Normal.Y < 0.7` rejects surfaces steeper than about 45 degrees (the normal of flat ground points straight up, `Y = 1`). The spawner calls this and simply tries again next time if it returns `nil`.

Second, shards should bob and spin. Doing it on the server would replicate a position change for every shard every frame to every client: wasted bandwidth for a purely visual effect. Instead, each client animates its own copy. The server places shards; a client controller moves their visuals locally:

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/ShardVisuals
local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")

local ShardVisuals = {}

type Entry = { model: Model, base: CFrame, phase: number }
local entries: { [Model]: Entry } = {}

local function add(instance: Instance)
	if instance:IsA("Model") and instance.PrimaryPart then
		entries[instance] = { model = instance, base = instance:GetPivot(), phase = math.random() * math.pi * 2 }
	end
end

local function remove(instance: Instance)
	if instance:IsA("Model") then
		entries[instance] = nil
	end
end

function ShardVisuals.start()
	for _, shard in CollectionService:GetTagged("Shard") do
		add(shard)
	end
	CollectionService:GetInstanceAddedSignal("Shard"):Connect(add)
	CollectionService:GetInstanceRemovedSignal("Shard"):Connect(remove)

	RunService.PreRender:Connect(function()
		local t = os.clock()
		for model, entry in entries do
			local bob = math.sin(t * 2 + entry.phase) * 0.5
			local spin = CFrame.Angles(0, t * 1.5 + entry.phase, 0)
			model:PivotTo(entry.base * CFrame.new(0, bob, 0) * spin)
		end
	end)
end

return ShardVisuals
```

The client's changes stay local, so the server's copy keeps its original position and the server's pickup checks use it. Because the bob is only half a stud, the difference does not matter. `GetInstanceRemovedSignal` fires when a tagged instance leaves the data model, including when the server destroys a collected shard and that removal replicates, and when streaming removes a distant shard (Chapter 18).

## 10.10 Projectiles

Fast projectiles (bullets, arrows, thrown shards) are rarely physical parts: a part moving hundreds of studs per second can pass through thin walls between physics steps, and replicating its position is expensive. The standard technique is a *raycast projectile*: each frame, advance the projectile along its path by `velocity × deltaTime` (plus gravity), and raycast the segment it covered this frame. A hit anywhere on the segment is a hit. The visual is a separate, purely cosmetic part or beam drawn on each client.

```lua
--!strict
-- Studio · a raycast projectile step (runs on the server for authority)
local RunService = game:GetService("RunService")

local GRAVITY = Vector3.new(0, -workspace.Gravity, 0)

local function fire(origin: Vector3, velocity: Vector3, ignore: { Instance }, onHit: (RaycastResult) -> ())
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore

	local position, v = origin, velocity
	local travelled, maxDistance = 0, 500
	local connection
	connection = RunService.Heartbeat:Connect(function(dt)
		local step = v * dt + GRAVITY * (0.5 * dt * dt)
		local result = workspace:Raycast(position, step, params)
		if result then
			connection:Disconnect()
			onHit(result)
			return
		end
		position += step
		v += GRAVITY * dt
		travelled += step.Magnitude
		if travelled > maxDistance then
			connection:Disconnect()
		end
	end)
end
```

For many projectiles, keep them in one list updated by a single `Heartbeat` connection rather than one connection each (Chapter 18). Community modules such as FastCast package this technique with extras (piercing, visual caching); the idea underneath is exactly this.

The usual multiplayer split: the client fires and simulates its own projectile at once for responsiveness and draws it; it tells the server the origin and direction; the server checks the origin is near the shooter and the fire rate is legal, simulates its own authoritative projectile, and applies any damage (Chapter 9's section on hits). Other clients receive "a projectile was fired from A in direction B" and draw their own cosmetic copy.

## 10.11 Explosions, forces and knockback

- **`Explosion`** instances push parts and break joints within `BlastRadius`. Set `DestroyJointRadiusPercent = 0` and handle damage yourself with the `Hit` event if you do not want characters to fall apart.
- **Knockback** on a character means changing its velocity on the machine that owns it, which is the victim's own client: the server fires that client with the impulse to apply. The server cannot take ownership of a player's character, so the client-applied impulse is the standard answer, and the server's movement guard must allow for it.
- **`ApplyImpulse`** on a part (`part:ApplyImpulse(vector)`) adds momentum to its assembly, on the machine that owns it. Use it for one-off kicks to loose objects.

## 10.12 Common mistakes

- **Moving unanchored parts by setting `CFrame` every frame.** It fights the physics engine and jitters. Use constraints or velocities, or anchor the part.
- **Setting a character's velocity on the server.** The owning client overwrites it. Apply character impulses on the client.
- **Creating new `RaycastParams` for every ray.** Create once, update the filter when needed.
- **Raycasting with a unit direction.** `workspace:Raycast(origin, direction.Unit)` looks only one stud ahead. Multiply by the length you want.
- **Forgetting `CanQuery`.** Parts with `CanQuery = false` are invisible to raycasts and spatial queries, which is easy to set by accident when optimising.
- **Leaving gameplay-critical objects under automatic network ownership.** Decide the owner yourself.

## Exercises

1. Write `placeInFrontOf(model: Model, character: Model, distance: number)` that pivots `model` to stand `distance` studs in front of the character's `HumanoidRootPart`, facing the same way.
2. Write a line-of-sight check `canSee(from: Vector3, to: Vector3, ignore: {Instance}): boolean` with one raycast. What should happen if the ray hits the target itself?
3. Build a launch pad: a part tagged `LaunchPad` with a `Power` attribute. When the local player's character touches it, a client controller sets the character's `HumanoidRootPart.AssemblyLinearVelocity` upward by `Power`. Explain why this runs on the client, and what the server's movement guard from Chapter 9 must allow for.
4. Make players unable to collide with each other using collision groups. Characters respawn with new parts, so hook `CharacterAdded` and handle parts added later.
5. Explain why `GetPartBoundsInRadius` can report a part that is not truly within the radius, and when that would matter.
6. Using the projectile step above, make a "shard sling": the server fires a small projectile from a turret at the nearest player every five seconds, and when it hits a character, knocks 2 shards off that player's unsaved round score. Which parts run on the server and which on the client?
7. Write `predictLanding(origin: Vector3, velocity: Vector3): Vector3?` that steps a projectile under gravity in 0.05-second steps with raycasts and returns where it would land, or `nil` after 5 seconds. Use it on the client to draw a dotted aiming arc.
